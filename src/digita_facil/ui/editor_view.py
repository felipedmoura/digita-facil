"""Tela de edição: onde o texto é colado e as opções são ajustadas."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, ttk
from typing import TYPE_CHECKING

from ..engine import estimate_seconds, format_duration, normalize_text
from .model import PRESET_LABELS
from .theme import style_text_widget
from .widgets import Segmented, Tooltip, card

if TYPE_CHECKING:  # pragma: no cover
    from ..app import App

FILE_TYPES = [
    ("Textos e código", "*.txt *.md *.csv *.json *.xml *.html *.css *.js *.ts *.py *.java *.cs *.sql *.yml *.yaml"),
    ("Todos os arquivos", "*.*"),
]


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


class EditorView(ttk.Frame):
    def __init__(self, master, app: "App"):
        super().__init__(master, padding=(20, 16, 20, 18))
        self.app = app
        self._notice_after = None
        self._tooltips = []
        f = app.fonts

        # ---------------------------------------------------------- cabeçalho
        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Digita Fácil", style="Title.TLabel").pack(side="left")
        self.theme_btn = ttk.Button(header, style="Ghost.TButton", takefocus=False,
                                    command=app.toggle_theme)
        self.theme_btn.pack(side="right")
        self._tip(self.theme_btn, "Alternar entre tema claro e escuro")
        ttk.Label(self, style="Muted.TLabel",
                  text="Cole um texto e ele será digitado onde você quiser, com pausa, "
                       "retomada e acompanhamento ao vivo.").pack(fill="x", pady=(2, 14))

        # ---------------------------------------------------------- editor
        ed = card(self, padding=0)
        ed.outer.pack(fill="both", expand=True)
        area = ttk.Frame(ed, style="Inner.TFrame")
        area.pack(fill="both", expand=True)
        self.text = tk.Text(area, wrap="word", undo=True, maxundo=-1, padx=16, pady=14,
                            height=8, width=40)
        scroll = ttk.Scrollbar(area, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", pady=4)
        self.text.pack(side="left", fill="both", expand=True)
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<Control-Return>", lambda e: (app.start(), "break")[1])
        self.text.bind("<Control-o>", lambda e: (self.open_file(), "break")[1])

        self.placeholder = ttk.Frame(area, style="Inner.TFrame")
        ttk.Label(self.placeholder, text="📋", font=(f.icon[0], 30), style="Card.TLabel").pack()
        ttk.Label(self.placeholder, text="Cole aqui o texto que deve ser digitado",
                  style="Section.TLabel").pack(pady=(8, 2))
        ttk.Label(self.placeholder, text="Use Ctrl+V, abra um arquivo ou comece a escrever.",
                  style="CardMuted.TLabel").pack()
        pbtns = ttk.Frame(self.placeholder, style="Inner.TFrame")
        pbtns.pack(pady=(14, 0))
        ttk.Button(pbtns, text="📋  Colar da área de transferência", style="Accent.TButton",
                   command=self.paste).pack(side="left")
        ttk.Button(pbtns, text="📂  Abrir arquivo…", command=self.open_file).pack(side="left", padx=(8, 0))
        ttk.Label(self.placeholder, style="CardMuted.TLabel",
                  text="Dica: em qualquer programa, copie um texto, clique onde ele deve "
                       "ser digitado e aperte F7.").pack(pady=(18, 0))
        for w in (self.placeholder, *self.placeholder.winfo_children()):
            if isinstance(w, ttk.Label):
                w.bind("<Button-1>", lambda e: self.focus_text())

        self.divider = tk.Frame(ed, height=1)
        self.divider.pack(fill="x")
        bar = ttk.Frame(ed, style="Inner.TFrame", padding=(8, 6))
        bar.pack(fill="x")
        self.toolbar = bar
        for label, cmd, tip in (
            ("📋  Colar", self.paste, "Substitui o texto pelo conteúdo da área de transferência (Ctrl+Z desfaz)"),
            ("📂  Abrir…", self.open_file, "Carrega um arquivo de texto (Ctrl+O)"),
            ("🕘  Recentes", self.show_history, "Textos digitados recentemente"),
            ("✕  Limpar", self.clear, "Apaga o texto (Ctrl+Z desfaz)"),
        ):
            b = ttk.Button(bar, text=label, style="CardGhost.TButton", command=cmd, takefocus=False)
            b.pack(side="left", padx=(0, 2))
            self._tip(b, tip)
            if cmd == self.show_history:
                self.history_btn = b
        self.stats = ttk.Label(bar, style="CardMuted.TLabel")
        self.stats.pack(side="right", padx=(0, 8))

        # ---------------------------------------------------------- velocidade / opções
        m = app.model
        sp = card(self, padding=(16, 12))
        sp.outer.pack(fill="x", pady=(12, 0))
        row = ttk.Frame(sp, style="Inner.TFrame")
        row.pack(fill="x")
        ttk.Label(row, text="Velocidade", style="Section.TLabel").pack(side="left")
        self.speed_hint = ttk.Label(row, style="CardMuted.TLabel")
        self.speed_hint.pack(side="left", padx=(10, 0))
        self.adv_btn = ttk.Button(row, style="CardGhost.TButton", takefocus=False,
                                  command=self.toggle_advanced)
        self.adv_btn.pack(side="right")
        Segmented(sp, m.preset, PRESET_LABELS).pack(fill="x", pady=(10, 0))

        self.advanced = ttk.Frame(sp, style="Inner.TFrame")
        grid = ttk.Frame(self.advanced, style="Inner.TFrame")
        grid.pack(fill="x", pady=(12, 0))
        for col, (label, var, rng, unit, tip) in enumerate((
            ("Intervalo entre teclas", m.delay, (0, 2000, 5), "ms",
             "Tempo base entre um caractere e outro. Os presets acima ajustam este valor."),
            ("Contagem inicial", m.countdown, (0, 60, 1), "s",
             "Tempo para você clicar na janela de destino depois de iniciar."),
            ("Contagem ao continuar", m.resume_countdown, (0, 30, 1), "s",
             "Tempo para reposicionar o cursor depois de uma pausa."),
        )):
            cell = ttk.Frame(grid, style="Inner.TFrame")
            cell.grid(row=0, column=col, sticky="w", padx=(0, 24))
            lbl = ttk.Label(cell, text=label, style="CardMuted.TLabel")
            lbl.pack(anchor="w")
            line = ttk.Frame(cell, style="Inner.TFrame")
            line.pack(anchor="w", pady=(2, 0))
            ttk.Spinbox(line, from_=rng[0], to=rng[1], increment=rng[2], width=6,
                        textvariable=var).pack(side="left")
            ttk.Label(line, text=unit, style="CardMuted.TLabel").pack(side="left", padx=(6, 0))
            self._tip(lbl, tip)

        checks = ttk.Frame(self.advanced, style="Inner.TFrame")
        checks.pack(fill="x", pady=(10, 0))
        for i, (label, var, tip) in enumerate((
            ("Ritmo humano", m.humanize,
             "Varia o intervalo entre teclas e faz pausas maiores depois de pontuação, como uma pessoa."),
            ("Simular erros de digitação", m.typos,
             "De vez em quando digita uma letra vizinha errada e corrige com Backspace, como uma pessoa."),
            ("Shift+Enter nas quebras de linha", m.shift_enter,
             "Para chats onde Enter envia a mensagem (WhatsApp, Teams, Slack, Discord)."),
            ("Ignorar indentação", m.skip_indent,
             "Não digita espaços/tabs do início das linhas. Use em editores de código que indentam sozinhos."),
            ("Modo compatibilidade", m.vk_mode,
             "Simula teclas físicas. Use se o programa de destino não receber o texto (acesso remoto, VMs, jogos)."),
            ("Failsafe no canto da tela", m.failsafe,
             "Levar o mouse ao canto superior esquerdo da tela pausa a digitação na hora."),
            ("Avisos sonoros", m.sound,
             "Toca um som ao concluir e quando a digitação pausar sozinha."),
        )):
            cb = ttk.Checkbutton(checks, text=label, variable=var, style="Card.TCheckbutton",
                                 takefocus=False)
            cb.grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 28))
            self._tip(cb, tip)

        # ---------------------------------------------------------- rodapé
        foot = ttk.Frame(self)
        foot.pack(fill="x", pady=(16, 0))
        self.start_btn = ttk.Button(foot, text="▶   Iniciar digitação", style="Primary.TButton",
                                    command=app.start)
        self.start_btn.pack(side="right")
        left = ttk.Frame(foot)
        left.pack(side="left", fill="x", expand=True)
        self.notice = ttk.Label(left, style="TLabel", font=f.bold)
        self.notice.pack(anchor="w")
        ttk.Label(left, style="Muted.TLabel",
                  text="F7 digita o que está copiado · F8 inicia/pausa · F9 cancela").pack(anchor="w")

        self.set_advanced(app.cfg.show_advanced)
        self.apply_palette()
        self.refresh()

    # ------------------------------------------------------------------ helpers
    def _tip(self, widget, text):
        self._tooltips.append(Tooltip(widget, text, lambda: self.app.palette, self.app.fonts.small))

    def apply_palette(self) -> None:
        p = self.app.palette
        style_text_widget(self.text, p, self.app.fonts.editor)
        self.divider.configure(bg=p.border)
        self.theme_btn.configure(text="☀  Tema claro" if p.name == "dark" else "🌙  Tema escuro")

    def get_text(self) -> str:
        return self.text.get("1.0", "end-1c")

    def set_text(self, value: str) -> None:
        self.text.edit_separator()
        self.text.delete("1.0", "end")
        self.text.insert("1.0", value)
        self.text.edit_separator()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self.refresh()

    def focus_text(self) -> None:
        self.text.focus_set()

    def notify(self, message: str, kind: str = "info", duration_ms: int = 6000) -> None:
        p = self.app.palette
        color = {"success": p.success, "warning": p.warning, "danger": p.danger,
                 "muted": p.muted}.get(kind, p.accent)
        self.notice.configure(text=message, foreground=color)
        if self._notice_after:
            self.after_cancel(self._notice_after)
        self._notice_after = self.after(duration_ms, lambda: self.notice.configure(text=""))

    # ------------------------------------------------------------------ ações
    def paste(self) -> None:
        try:
            data = self.clipboard_get()
        except tk.TclError:
            self.notify("A área de transferência não contém texto.", "warning")
            return
        if not data:
            self.notify("A área de transferência está vazia.", "warning")
            return
        self.set_text(normalize_text(data))
        self.notify("Texto colado. Ctrl+Z desfaz.", "success", 3500)

    def open_file(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="Abrir arquivo de texto",
                                          filetypes=FILE_TYPES)
        if not path:
            return
        data = None
        for enc in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                with open(path, encoding=enc) as fh:
                    data = fh.read()
                break
            except UnicodeDecodeError:
                continue
            except OSError as exc:
                self.notify(f"Não foi possível abrir o arquivo: {exc.strerror}", "danger")
                return
        if data is not None:
            self.set_text(normalize_text(data))
            self.notify("Arquivo carregado.", "success", 3500)

    def show_history(self) -> None:
        history = self.app.cfg.history
        p = self.app.palette
        menu = tk.Menu(self, tearoff=False, bg=p.surface, fg=p.text, activebackground=p.accent,
                       activeforeground=p.accent_text, disabledforeground=p.muted,
                       font=self.app.fonts.body, bd=1, relief="solid")
        if not history:
            menu.add_command(label="Nenhum texto digitado ainda", state="disabled")
        for text in history:
            menu.add_command(label=self._history_label(text),
                             command=lambda t=text: self._use_history(t))
        if history:
            menu.add_separator()
            menu.add_command(label="Limpar histórico", command=self._clear_history)
        btn = self.history_btn
        menu.tk_popup(btn.winfo_rootx(), btn.winfo_rooty() + btn.winfo_height())

    @staticmethod
    def _history_label(text: str) -> str:
        first = " ".join(text.split())
        preview = first if len(first) <= 60 else first[:57].rstrip() + "…"
        return f"{preview}   ({fmt_int(len(text))} car.)"

    def _use_history(self, text: str) -> None:
        self.set_text(text)
        self.notify("Texto do histórico carregado. Ctrl+Z desfaz.", "success", 3500)

    def _clear_history(self) -> None:
        self.app.cfg.history.clear()
        self.notify("Histórico apagado.", "muted", 3500)

    def clear(self) -> None:
        if self.get_text():
            self.set_text("")
            self.notify("Texto apagado. Ctrl+Z desfaz.", "muted", 3500)
        self.focus_text()

    def toggle_advanced(self) -> None:
        self.set_advanced(not self.advanced.winfo_ismapped())

    def set_advanced(self, show: bool) -> None:
        if show:
            self.advanced.pack(fill="x")
        else:
            self.advanced.pack_forget()
        self.app.cfg.show_advanced = show
        self.adv_btn.configure(text="Opções avançadas  ▴" if show else "Opções avançadas  ▾")

    # ------------------------------------------------------------------ estado
    def _on_modified(self, _e=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.refresh()

    def refresh(self) -> None:
        text = self.get_text()
        empty = not text
        if empty:
            self.placeholder.place(relx=0.5, rely=0.47, anchor="center")
        else:
            self.placeholder.place_forget()

        if empty:
            self.stats.configure(text="Nenhum texto")
        else:
            words = len(text.split())
            eta = estimate_seconds(len(text), self.app.model.typing_settings())
            self.stats.configure(
                text=f"{fmt_int(len(text))} caracteres · {fmt_int(words)} palavras · ~{format_duration(eta)}")
        self.start_btn.state(["disabled"] if not text.strip() else ["!disabled"])
        self.speed_hint.configure(text=self.app.model.speed_description())
