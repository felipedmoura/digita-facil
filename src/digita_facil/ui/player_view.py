"""Player compacto exibido durante a digitação (sempre no topo, sem roubar foco)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

from ..engine import AstralIndex, format_duration
from .editor_view import fmt_int
from .model import PRESET_LABELS
from .phase import Phase
from .theme import style_text_widget
from .widgets import Segmented, StatusPill, card

if TYPE_CHECKING:  # pragma: no cover
    from ..app import App


class PlayerView(ttk.Frame):
    def __init__(self, master, app: "App"):
        super().__init__(master, padding=(14, 12, 14, 14))
        self.app = app
        self._index = AstralIndex("")
        self._drawn_pos = -1
        self._total = 0
        self._phase = None
        f = app.fonts

        # ---------------------------------------------------------- topo
        top = ttk.Frame(self)
        top.pack(fill="x")
        self.pill = StatusPill(top, font=f.bold)
        self.pill.pack(side="left")
        self.percent = ttk.Label(top, font=f.stat)
        self.percent.pack(side="right")

        # ---------------------------------------------------------- prévia
        body = card(self, padding=0)
        body.outer.pack(fill="both", expand=True, pady=(10, 0))
        self.body = body
        self.preview = tk.Text(body, wrap="word", padx=12, pady=10, height=5, width=30,
                               cursor="arrow", state="disabled")
        scroll = ttk.Scrollbar(body, command=self.preview.yview)
        self.preview.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", pady=4)
        self.preview.pack(side="left", fill="both", expand=True)
        self.preview.bind("<Button-1>", self._on_preview_click)

        self.overlay = ttk.Frame(body, style="Inner.TFrame")
        self.count_lbl = ttk.Label(self.overlay, style="Countdown.TLabel")
        self.count_lbl.pack()
        self.count_title = ttk.Label(self.overlay, style="Section.TLabel")
        self.count_title.pack(pady=(2, 2))
        ttk.Label(self.overlay, style="CardMuted.TLabel", justify="center",
                  text="Esta janela não rouba o foco: pode clicar\nnos botões sem perder o cursor.").pack()

        # ---------------------------------------------------------- progresso
        self.progress = ttk.Progressbar(self, maximum=1, value=0)
        self.progress.pack(fill="x", pady=(12, 0))
        stats = ttk.Frame(self)
        stats.pack(fill="x", pady=(6, 0))
        self.count_text = ttk.Label(stats, style="Muted.TLabel")
        self.count_text.pack(side="left")
        self.time_text = ttk.Label(stats, style="Muted.TLabel")
        self.time_text.pack(side="right")
        self.hint = ttk.Label(self, style="Muted.TLabel", wraplength=420, justify="left")
        self.hint.pack(fill="x", pady=(8, 0))
        self.bind("<Configure>", lambda e: self.hint.configure(wraplength=max(200, e.width - 30)))

        # ---------------------------------------------------------- velocidade
        speed = ttk.Frame(self)
        speed.pack(fill="x", pady=(10, 0))
        ttk.Label(speed, text="Velocidade", style="Muted.TLabel").pack(side="left", padx=(0, 10))
        self.speed = Segmented(speed, app.model.preset, PRESET_LABELS, style="TFrame")
        self.speed.pack(side="left", fill="x", expand=True)

        # ---------------------------------------------------------- controles
        ctrl = ttk.Frame(self)
        ctrl.pack(fill="x", pady=(12, 0))
        ctrl.columnconfigure(0, weight=3, uniform="c")
        ctrl.columnconfigure(1, weight=2, uniform="c")
        self.main_btn = ttk.Button(ctrl, style="Primary.TButton", command=self._main_action,
                                   takefocus=False)
        self.main_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.side_btn = ttk.Button(ctrl, style="Danger.TButton", command=self._side_action,
                                   takefocus=False)
        self.side_btn.grid(row=0, column=1, sticky="ew")

        self.apply_palette()

    # ------------------------------------------------------------------ dados
    def load(self, text: str) -> None:
        self._index = AstralIndex(text, enabled=tk.TkVersion < 9)
        self._total = len(text)
        self._drawn_pos = -1
        t = self.preview
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("1.0", text)
        t.configure(state="disabled")
        t.see("1.0")
        self.progress.configure(maximum=max(self._total, 1), value=0,
                                style="Horizontal.TProgressbar")

    def apply_palette(self) -> None:
        p = self.app.palette
        style_text_widget(self.preview, p, self.app.fonts.preview)
        self.preview.tag_configure("done", foreground=p.done_fg, background=p.done_bg)
        self.preview.tag_configure("current", foreground=p.current_fg, background=p.current_bg)
        if self._phase is not None:
            self.set_phase(self._phase)

    # ------------------------------------------------------------------ estado
    def set_phase(self, phase: Phase, message: Optional[str] = None) -> None:
        self._phase = phase
        p = self.app.palette
        warn = False
        if phase is Phase.COUNTDOWN:
            self.pill.set("⏳  Preparando", p.accent, p.accent_soft)
            self.main_btn.configure(text="❚❚  Pausar  (F8)")
            self.side_btn.configure(text="■  Cancelar  (F9)", style="Danger.TButton")
            hint = "Clique na janela e no ponto onde o texto deve ser digitado."
        elif phase is Phase.TYPING:
            self.pill.set("●  Digitando", p.success, p.success_soft)
            self.main_btn.configure(text="❚❚  Pausar  (F8)")
            self.side_btn.configure(text="■  Cancelar  (F9)", style="Danger.TButton")
            hint = "F8 pausa · F9 cancela · a velocidade pode ser alterada a qualquer momento."
        elif phase is Phase.PAUSED:
            self.pill.set("❚❚  Pausado", p.warning, p.warning_soft)
            self.main_btn.configure(text="▶  Continuar  (F8)")
            self.side_btn.configure(text="■  Cancelar  (F9)", style="Danger.TButton")
            hint = "Clique em qualquer ponto do texto acima para escolher de onde continuar."
            warn = bool(message)
        else:  # DONE
            self.pill.set("✔  Concluído", p.success, p.success_soft)
            self.main_btn.configure(text="↻  Digitar de novo")
            self.side_btn.configure(text="Voltar ao editor", style="Big.TButton")
            hint = "Tudo pronto! Digite de novo ou volte ao editor para outro texto."
            self.progress.configure(style="Done.Horizontal.TProgressbar")
        self.hint.configure(text=f"⚠  {message}" if warn else (message or hint),
                            foreground=p.warning if warn else p.muted)
        self.preview.configure(cursor="hand2" if phase is Phase.PAUSED else "arrow")
        if phase is not Phase.COUNTDOWN:
            self.hide_countdown()

    def show_countdown(self, seconds: int, resuming: bool) -> None:
        self.count_lbl.configure(text=str(seconds))
        self.count_title.configure(
            text="Continuando em…" if resuming else "Clique onde o texto deve ser digitado")
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.overlay.lift()

    def hide_countdown(self) -> None:
        self.overlay.place_forget()

    def update_progress(self, pos: int, elapsed: float, remaining: float) -> None:
        total = self._total
        pos = min(pos, total)
        if pos != self._drawn_pos:
            self._drawn_pos = pos
            t = self.preview
            cur = f"1.0+{self._index.to_tk(pos)}c"
            t.tag_remove("done", "1.0", "end")
            t.tag_remove("current", "1.0", "end")
            t.tag_add("done", "1.0", cur)
            if pos < total:
                t.tag_add("current", cur, f"{cur}+1c")
            t.see(cur)
        pct = pos * 100 // max(total, 1)
        self.progress.configure(value=pos)
        self.percent.configure(text=f"{pct}%")
        self.count_text.configure(text=f"{fmt_int(pos)} de {fmt_int(total)} caracteres")
        if pos >= total:
            self.time_text.configure(text=f"⏱ {format_duration(elapsed)}")
        else:
            self.time_text.configure(
                text=f"⏱ {format_duration(elapsed)}  ·  faltam ~{format_duration(remaining)}")

    # ------------------------------------------------------------------ eventos
    def _main_action(self):
        if self._phase is Phase.DONE:
            self.app.restart()
        else:
            self.app.toggle()

    def _side_action(self):
        if self._phase is Phase.DONE:
            self.app.back_to_editor()
        else:
            self.app.cancel()

    def _on_preview_click(self, e):
        if self._phase is Phase.PAUSED:
            idx = self.preview.index(f"@{e.x},{e.y}")
            offset = self.preview.count("1.0", idx, "chars")
            tk_offset = offset[0] if offset else 0
            self.app.seek(self._index.from_tk(tk_offset))
        return "break"
