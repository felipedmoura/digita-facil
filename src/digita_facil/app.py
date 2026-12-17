"""Controlador principal: liga a interface ao motor de digitação."""

from __future__ import annotations

import logging
import logging.handlers
import queue
import sys
import time
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from . import APP_NAME, __version__
from .config import data_dir, load_config, save_config
from .engine import JobEvent, TypingJob, estimate_seconds, normalize_text
from .ui.editor_view import EditorView, fmt_int
from .ui.model import SettingsModel
from .ui.phase import Phase
from .ui.player_view import PlayerView
from .ui.theme import DARK, LIGHT, Fonts, Palette, apply_theme
from .winapi import VK_F7, VK_F8, VK_F9, HotkeyListener, WindowsBackend, system

log = logging.getLogger("digita_facil")

HK_TOGGLE = 1
HK_CANCEL = 2
HK_CLIPBOARD = 3

RUNNING_PHASES = (Phase.COUNTDOWN, Phase.TYPING, Phase.PAUSED)


class App:
    POLL_MS = 50

    def __init__(self, root: tk.Tk):
        self.root = root
        self.cfg = load_config()
        self.fonts = Fonts(root)
        self.palette = self._resolve_palette()
        apply_theme(root, self.palette, self.fonts)
        self.scale = root.winfo_fpixels("1i") / 96

        self.events: "queue.Queue[tuple]" = queue.Queue()
        self.backend = WindowsBackend()
        self.phase = Phase.EDITING
        self.job: Optional[TypingJob] = None
        self._countdown_after = None
        self._countdown_left = 0
        self._resuming = False
        self._typing_since: Optional[float] = None
        self._elapsed = 0.0

        self.model = SettingsModel(root, self.cfg, self._on_settings_changed)

        root.title(APP_NAME)
        self.container = ttk.Frame(root)
        self.container.pack(fill="both", expand=True)
        self.editor = EditorView(self.container, self)
        self.player = PlayerView(self.container, self)
        self.editor.set_text(self.cfg.draft)
        self.editor.text.edit_reset()
        self.editor.pack(fill="both", expand=True)
        root.minsize(self.px(600), self.px(560))
        root.geometry(self.cfg.editor_geometry or self._default_editor_geometry())

        root.update_idletasks()
        self.hwnd = system.toplevel_handle(root.winfo_id())
        system.set_dark_title_bar(self.hwnd, self.palette.name == "dark")

        self.hotkeys = HotkeyListener(
            {HK_TOGGLE: (VK_F8, "F8"), HK_CANCEL: (VK_F9, "F9"), HK_CLIPBOARD: (VK_F7, "F7")},
            on_hotkey=lambda hid: self.events.put(("hotkey", hid)),
            on_register_failed=lambda names: self.events.put(("hotkey_failed", names)),
        )
        self.hotkeys.start()

        root.protocol("WM_DELETE_WINDOW", self.on_close)
        root.report_callback_exception = self._report_exception
        self.editor.focus_text()
        self._poll()
        log.info("%s %s iniciado", APP_NAME, __version__)

    # ------------------------------------------------------------------ util
    def px(self, value: float) -> int:
        return int(value * self.scale)

    def _resolve_palette(self) -> Palette:
        if self.cfg.theme == "dark":
            return DARK
        if self.cfg.theme == "light":
            return LIGHT
        return DARK if system.system_prefers_dark() else LIGHT

    def _default_editor_geometry(self) -> str:
        left, top, right, bottom = system.work_area()
        w = min(self.px(880), right - left - 40)
        h = min(self.px(760), bottom - top - 40)
        return f"{w}x{h}+{left + (right - left - w) // 2}+{top + (bottom - top - h) // 2}"

    def _default_player_geometry(self) -> str:
        _left, _top, right, bottom = system.work_area()
        w, h = self.px(500), self.px(480)
        margin = self.px(24)
        return f"{w}x{h}+{right - w - margin}+{bottom - h - margin}"

    def toggle_theme(self) -> None:
        self.palette = LIGHT if self.palette.name == "dark" else DARK
        self.cfg.theme = self.palette.name
        apply_theme(self.root, self.palette, self.fonts)
        system.set_dark_title_bar(self.hwnd, self.palette.name == "dark")
        self.editor.apply_palette()
        self.player.apply_palette()

    def _on_settings_changed(self) -> None:
        if self.job is not None:
            self.model.apply_to(self.job.settings)
        if hasattr(self, "editor"):
            self.editor.refresh()

    # ------------------------------------------------------------------ telas
    def _show_player(self) -> None:
        if self.editor.winfo_ismapped():
            self.cfg.editor_geometry = self.root.geometry()
            self.editor.pack_forget()
        self.player.pack(fill="both", expand=True)
        self.root.minsize(self.px(400), self.px(400))
        self.root.geometry(self.cfg.player_geometry or self._default_player_geometry())
        self.root.attributes("-topmost", True)
        system.set_no_activate(self.hwnd, True)

    def _show_editor(self) -> None:
        if self.player.winfo_ismapped():
            self.cfg.player_geometry = self.root.geometry()
            self.player.pack_forget()
        system.set_no_activate(self.hwnd, False)
        self.root.attributes("-topmost", False)
        self.editor.pack(fill="both", expand=True)
        self.root.minsize(self.px(600), self.px(560))
        self.root.geometry(self.cfg.editor_geometry or self._default_editor_geometry())
        self.editor.refresh()
        self.editor.focus_text()

    # ------------------------------------------------------------------ fluxo
    def toggle(self) -> None:
        """Ação principal (botão grande e F8)."""
        if self.phase is Phase.EDITING:
            self.start()
        elif self.phase in (Phase.COUNTDOWN, Phase.TYPING):
            self.pause()
        elif self.phase is Phase.PAUSED:
            self.resume()
        elif self.phase is Phase.DONE:
            self.restart()

    def start(self) -> None:
        if self.phase is not Phase.EDITING:
            return
        text = normalize_text(self.editor.get_text())
        if not text.strip():
            self.editor.notify("Cole ou digite um texto antes de iniciar.", "warning")
            self.editor.focus_text()
            return
        self._launch(text)

    def type_clipboard(self) -> None:
        """F7: carrega a área de transferência e começa, sem passar pelo editor."""
        if self.phase not in (Phase.EDITING, Phase.DONE):
            return
        try:
            text = normalize_text(self.root.clipboard_get())
        except tk.TclError:
            text = ""
        if not text.strip():
            self.editor.notify("F7: a área de transferência não contém texto.", "warning")
            return
        self.editor.set_text(text)
        self.phase = Phase.EDITING
        self._launch(text)

    def restart(self) -> None:
        if self.phase is Phase.DONE and self.job is not None:
            self._launch(self.job.text)

    def _launch(self, text: str) -> None:
        self.job = TypingJob(text, self.model.typing_settings(), self.backend,
                             self._on_job_event, own_window=self.hwnd)
        self._elapsed = 0.0
        self._typing_since = None
        self.cfg.add_history(text)
        self.player.load(text)
        self._show_player()
        log.info("Digitação preparada: %d caracteres", len(text))
        self._start_countdown(self.model.countdown_secs(), resuming=False)

    def pause(self, reason: Optional[str] = None) -> None:
        if self.phase not in (Phase.COUNTDOWN, Phase.TYPING) or self.job is None:
            return
        self._cancel_countdown()
        self.job.pause()
        self._stop_clock()
        self.phase = Phase.PAUSED
        self.player.set_phase(Phase.PAUSED, reason)
        self._update_player()

    def resume(self) -> None:
        if self.phase is Phase.PAUSED:
            self._start_countdown(self.model.resume_secs(), resuming=True)

    def seek(self, pos: int) -> None:
        if self.phase is Phase.PAUSED and self.job is not None:
            self.job.seek(pos)
            self.player.set_phase(Phase.PAUSED,
                                  f"Vai continuar a partir do caractere {fmt_int(self.job.pos + 1)}.")
            self.player.hint.configure(foreground=self.palette.accent)
            self._update_player()

    def cancel(self) -> None:
        if self.phase is Phase.DONE:
            self.back_to_editor()
            return
        if self.phase not in RUNNING_PHASES or self.job is None:
            return
        job = self.job
        job.cancel()
        self._cancel_countdown()
        self._stop_clock()
        log.info("Digitação cancelada em %d/%d", job.pos, job.total)
        self.back_to_editor(
            f"Digitação cancelada em {fmt_int(job.pos)} de {fmt_int(job.total)} caracteres.", "muted")

    def back_to_editor(self, message: Optional[str] = None, kind: str = "info") -> None:
        self.phase = Phase.EDITING
        self.job = None
        self._show_editor()
        if message:
            self.editor.notify(message, kind)

    def _finish(self) -> None:
        self._stop_clock()
        self.phase = Phase.DONE
        self.player.set_phase(Phase.DONE)
        self._update_player()
        if self.model.sound.get():
            system.play_sound("done")
        log.info("Digitação concluída em %.1fs", self._elapsed)

    # ------------------------------------------------------------------ contagem
    def _start_countdown(self, seconds: int, resuming: bool) -> None:
        self._cancel_countdown()
        self.phase = Phase.COUNTDOWN
        self._countdown_left = seconds
        self._resuming = resuming
        self.player.set_phase(Phase.COUNTDOWN)
        self._countdown_tick()

    def _countdown_tick(self) -> None:
        if self.phase is not Phase.COUNTDOWN:
            return
        if self._countdown_left <= 0:
            self._countdown_after = None
            self._begin_typing()
            return
        self.player.show_countdown(self._countdown_left, self._resuming)
        self._countdown_left -= 1
        self._countdown_after = self.root.after(1000, self._countdown_tick)

    def _cancel_countdown(self) -> None:
        if self._countdown_after:
            self.root.after_cancel(self._countdown_after)
            self._countdown_after = None

    def _begin_typing(self) -> None:
        self.phase = Phase.TYPING
        self.player.set_phase(Phase.TYPING)
        self.model.apply_to(self.job.settings)
        self._typing_since = time.monotonic()
        self.job.resume()

    # ------------------------------------------------------------------ relógio
    def _stop_clock(self) -> None:
        if self._typing_since is not None:
            self._elapsed += time.monotonic() - self._typing_since
            self._typing_since = None

    def _elapsed_now(self) -> float:
        running = time.monotonic() - self._typing_since if self._typing_since else 0.0
        return self._elapsed + running

    # ------------------------------------------------------------------ eventos
    def _on_job_event(self, kind: JobEvent, message: str) -> None:
        # Chamado na thread de digitação: só enfileira.
        self.events.put(("job", self.job, kind, message))

    def _poll(self) -> None:
        try:
            while True:
                self._handle_event(self.events.get_nowait())
        except queue.Empty:
            pass
        if self.phase in RUNNING_PHASES:
            self._update_player()
        self.root.after(self.POLL_MS, self._poll)

    def _handle_event(self, event: tuple) -> None:
        kind = event[0]
        if kind == "hotkey":
            if event[1] == HK_TOGGLE:
                self.toggle()
            elif event[1] == HK_CANCEL:
                self.cancel()
            elif event[1] == HK_CLIPBOARD:
                self.type_clipboard()
        elif kind == "hotkey_failed":
            self.editor.notify(
                f"Atalho(s) {', '.join(event[1])} em uso por outro programa — use os botões.",
                "warning", 10000)
        elif kind == "job":
            _, job, job_event, message = event
            if job is not self.job:
                return  # evento de uma digitação já encerrada
            if job_event is JobEvent.FINISHED and self.phase is Phase.TYPING:
                self._finish()
            elif job_event is JobEvent.AUTO_PAUSED and self.phase is Phase.TYPING:
                self.pause(message)
                if self.model.sound.get():
                    system.play_sound("warning")
            elif job_event is JobEvent.FAILED:
                self.pause(f"Erro ao digitar: {message}")

    def _update_player(self) -> None:
        job = self.job
        if job is None:
            return
        remaining = estimate_seconds(job.remaining, job.settings)
        self.player.update_progress(job.pos, self._elapsed_now(), remaining)

    # ------------------------------------------------------------------ saída
    def _report_exception(self, exc, val, tb) -> None:
        log.error("Erro não tratado na interface", exc_info=(exc, val, tb))
        messagebox.showerror(APP_NAME, f"Ocorreu um erro inesperado:\n\n{val}\n\n"
                                       f"Detalhes em: {log_file()}", parent=self.root)

    def on_close(self) -> None:
        if self.job is not None:
            self.job.cancel()
        self.hotkeys.stop()
        if self.editor.winfo_ismapped():
            self.cfg.editor_geometry = self.root.geometry()
        elif self.player.winfo_ismapped():
            self.cfg.player_geometry = self.root.geometry()
        self.model.store(self.cfg)
        self.cfg.draft = self.editor.get_text()
        save_config(self.cfg)
        log.info("Encerrado")
        self.root.destroy()


# ---------------------------------------------------------------------- main
def log_file():
    return data_dir() / "digita_facil.log"


def setup_logging() -> None:
    handlers = []
    try:
        data_dir().mkdir(parents=True, exist_ok=True)
        handlers.append(logging.handlers.RotatingFileHandler(
            log_file(), maxBytes=512_000, backupCount=2, encoding="utf-8"))
    except OSError:
        pass
    if sys.stderr is not None:  # pythonw não tem console
        handlers.append(logging.StreamHandler())
    logging.basicConfig(level=logging.INFO, handlers=handlers,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def main() -> None:
    setup_logging()
    system.enable_dpi_awareness()
    root = tk.Tk()
    root.withdraw()
    App(root)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
