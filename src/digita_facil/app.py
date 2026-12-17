"""Controlador principal: liga a interface (Qt) ao motor de digitação."""

from __future__ import annotations

import logging
import logging.handlers
import sys
import time
from typing import Optional

from PySide6.QtCore import QByteArray, QObject, QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QMessageBox

from . import APP_NAME, __version__
from .config import data_dir, load_config, save_config
from .engine import JobEvent, TypingJob, estimate_seconds, normalize_text
from .ui import icons, theme
from .ui.editor_window import EditorWindow, fmt_int
from .ui.phase import Phase
from .ui.player_window import PlayerWindow
from .ui.settings_dialog import SettingsDialog
from .ui.settings_store import SettingsStore
from .winapi import VK_F7, VK_F8, VK_F9, HotkeyListener, WindowsBackend, system

log = logging.getLogger("digita_facil")

HK_TOGGLE = 1
HK_CANCEL = 2
HK_CLIPBOARD = 3
APP_ID = "IgnisVision.DigitaFacil"

RUNNING_PHASES = (Phase.COUNTDOWN, Phase.TYPING, Phase.PAUSED)


class Bridge(QObject):
    """Leva eventos de outras threads para a thread da interface."""

    hotkey = Signal(int)
    hotkey_failed = Signal(list)
    job_event = Signal(object, object, str)


class App(QObject):
    TICK_MS = 50

    def __init__(self, qapp: QApplication):
        super().__init__()
        self.qapp = qapp
        self.cfg = load_config()
        self.store = SettingsStore(self.cfg)
        theme.apply(qapp, self._palette())

        self.backend = WindowsBackend()
        self.phase = Phase.EDITING
        self.job: Optional[TypingJob] = None
        self._countdown_left = 0
        self._typing_since: Optional[float] = None
        self._elapsed = 0.0

        self.bridge = Bridge()
        self.bridge.hotkey.connect(self._on_hotkey)
        self.bridge.hotkey_failed.connect(self._on_hotkey_failed)
        self.bridge.job_event.connect(self._on_job_event)

        self.editor = EditorWindow(self.store)
        self.player = PlayerWindow(self.store)
        self.editor.start_requested.connect(self.start)
        self.editor.settings_requested.connect(self.open_settings)
        self.editor.theme_toggle_requested.connect(self.toggle_theme)
        self.editor.closing.connect(self.shutdown)
        self.player.main_clicked.connect(self.toggle)
        self.player.side_clicked.connect(self.cancel)
        self.player.seek_requested.connect(self.seek)
        self.store.theme_changed.connect(self._apply_theme)
        hints = qapp.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(lambda *_: self._apply_theme())

        self.editor.set_text(self.cfg.draft)
        self.editor.text.document().clearUndoRedoStacks()
        self._restore_geometry()
        self.editor.apply_theme()

        self.countdown_timer = QTimer(self)
        self.countdown_timer.setInterval(1000)
        self.countdown_timer.timeout.connect(self._countdown_tick)
        self.tick_timer = QTimer(self)
        self.tick_timer.setInterval(self.TICK_MS)
        self.tick_timer.timeout.connect(self._update_player)

        self.hotkeys = HotkeyListener(
            {HK_TOGGLE: (VK_F8, "F8"), HK_CANCEL: (VK_F9, "F9"), HK_CLIPBOARD: (VK_F7, "F7")},
            on_hotkey=self.bridge.hotkey.emit,
            on_register_failed=self.bridge.hotkey_failed.emit,
        )
        self.hotkeys.start()

    def show(self) -> None:
        self.editor.show()
        self._set_title_bar(self.editor)
        self.editor.text.setFocus()
        log.info("%s %s iniciado", APP_NAME, __version__)

    # ------------------------------------------------------------------ tema
    def _palette(self) -> theme.Palette:
        mode = self.cfg.theme
        if mode == "dark":
            return theme.DARK
        if mode == "light":
            return theme.LIGHT
        return theme.DARK if system.system_prefers_dark() else theme.LIGHT

    def toggle_theme(self) -> None:
        self.store.set_option("theme", "light" if theme.current().is_dark else "dark")

    def _apply_theme(self) -> None:
        palette = self._palette()
        if palette is theme.current():
            return
        theme.apply(self.qapp, palette)
        self.editor.apply_theme()
        self.player.apply_theme()
        for w in self.qapp.topLevelWidgets():
            if w.isVisible() and not (w.windowFlags() & Qt.FramelessWindowHint):
                self._set_title_bar(w)

    @staticmethod
    def _set_title_bar(window) -> None:
        system.set_dark_title_bar(int(window.winId()), theme.current().is_dark)

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.store, self.editor)
        self._set_title_bar(dialog)
        dialog.exec()
        self.editor.refresh()

    # ------------------------------------------------------------------ janelas
    def _restore_geometry(self) -> None:
        if self.cfg.editor_geometry and self.editor.restoreGeometry(
                QByteArray.fromBase64(self.cfg.editor_geometry.encode())):
            return
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.editor.resize(min(940, area.width() - 80), min(780, area.height() - 60))
        self.editor.move(area.center() - self.editor.rect().center())

    def _show_player(self) -> None:
        if self.editor.isVisible():
            self.cfg.editor_geometry = bytes(self.editor.saveGeometry().toBase64()).decode()
            self.editor.hide()
        if self.player.isVisible():
            return
        self.player.adjustSize()
        placed = False
        if self.cfg.player_geometry:
            try:
                x, y = (int(v) for v in self.cfg.player_geometry.split(","))
                self.player.move(QPoint(x, y))
                placed = any(s.availableGeometry().contains(self.player.geometry().center())
                             for s in QGuiApplication.screens())
            except ValueError:
                pass
        if not placed:
            self.player.place_default()
        self.player.show()
        system.set_no_activate(int(self.player.winId()), True)

    def _show_editor(self) -> None:
        if self.player.isVisible():
            self.cfg.player_geometry = f"{self.player.x()},{self.player.y()}"
            self.player.hide()
        self.editor.show()
        self.editor.raise_()
        self.editor.activateWindow()
        self.editor.text.setFocus()
        self._set_title_bar(self.editor)

    # ------------------------------------------------------------------ fluxo
    def toggle(self) -> None:
        """Ação principal (botão do player e F8)."""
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
            return
        self._launch(text)

    def type_clipboard(self) -> None:
        """F7: carrega a área de transferência e começa, sem passar pelo editor."""
        if self.phase not in (Phase.EDITING, Phase.DONE):
            return
        text = normalize_text(QApplication.clipboard().text())
        if not text.strip():
            self.editor.notify("F7: a área de transferência não contém texto.", "warning")
            return
        self.editor.set_text(text)
        self._launch(text)

    def restart(self) -> None:
        if self.phase is Phase.DONE and self.job is not None:
            self._launch(self.job.text)

    def _launch(self, text: str) -> None:
        holder = {}

        def on_event(kind: JobEvent, message: str) -> None:  # thread de digitação
            self.bridge.job_event.emit(holder.get("job"), kind, message)

        # cfg.typing é passado por referência: mudar a velocidade vale na hora.
        self.job = holder["job"] = TypingJob(
            text, self.cfg.typing, self.backend, on_event, own_window=int(self.player.winId()))
        self.cfg.add_history(text)
        self._elapsed = 0.0
        self._typing_since = None
        self.player.load(text)
        self._show_player()
        log.info("Digitação preparada: %d caracteres", len(text))
        self._start_countdown(self.cfg.countdown, resuming=False)
        self.tick_timer.start()

    def pause(self, reason: Optional[str] = None, warn: bool = False) -> None:
        if self.phase not in (Phase.COUNTDOWN, Phase.TYPING) or self.job is None:
            return
        self.countdown_timer.stop()
        self.job.pause()
        self._stop_clock()
        self.phase = Phase.PAUSED
        self.player.set_phase(Phase.PAUSED, reason, warn)
        self._update_player()

    def resume(self) -> None:
        if self.phase is Phase.PAUSED:
            self._start_countdown(self.cfg.resume_countdown, resuming=True)

    def seek(self, pos: int) -> None:
        if self.phase is Phase.PAUSED and self.job is not None:
            self.job.seek(pos)
            self.player.set_phase(
                Phase.PAUSED, f"Vai continuar a partir do caractere {fmt_int(self.job.pos + 1)}.")
            self._update_player()

    def cancel(self) -> None:
        """F9 / botão secundário: cancela, ou volta ao editor se já concluiu."""
        if self.phase is Phase.DONE:
            self.back_to_editor()
            return
        if self.phase not in RUNNING_PHASES or self.job is None:
            return
        job = self.job
        job.cancel()
        self.countdown_timer.stop()
        self._stop_clock()
        log.info("Digitação cancelada em %d/%d", job.pos, job.total)
        self.back_to_editor(
            f"Digitação cancelada em {fmt_int(job.pos)} de {fmt_int(job.total)} caracteres")

    def back_to_editor(self, message: Optional[str] = None, kind: str = "info") -> None:
        self.phase = Phase.EDITING
        self.job = None
        self.tick_timer.stop()
        self._show_editor()
        if message:
            self.editor.notify(message, kind)

    def _finish(self) -> None:
        self._stop_clock()
        self.phase = Phase.DONE
        self.tick_timer.stop()
        self.player.set_done_summary(self.job.total, self._elapsed)
        self.player.set_phase(Phase.DONE)
        self._update_player()
        if self.cfg.sound:
            system.play_sound("done")
        log.info("Digitação concluída em %.1fs", self._elapsed)

    # ------------------------------------------------------------------ contagem
    def _start_countdown(self, seconds: int, resuming: bool) -> None:
        self.countdown_timer.stop()
        self.phase = Phase.COUNTDOWN
        self._countdown_left = seconds
        if seconds <= 0:
            self._begin_typing()
            return
        self.player.set_phase(Phase.COUNTDOWN)
        self.player.show_countdown(seconds, resuming)
        self.countdown_timer.start()

    def _countdown_tick(self) -> None:
        self._countdown_left -= 1
        if self._countdown_left <= 0:
            self.countdown_timer.stop()
            self._begin_typing()

    def _begin_typing(self) -> None:
        self.phase = Phase.TYPING
        self.player.set_phase(Phase.TYPING)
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

    def _update_player(self) -> None:
        if self.job is not None:
            remaining = estimate_seconds(self.job.remaining, self.job.settings)
            self.player.update_progress(self.job.pos, self._elapsed_now(), remaining)

    # ------------------------------------------------------------------ eventos
    def _on_hotkey(self, hid: int) -> None:
        if hid == HK_TOGGLE:
            self.toggle()
        elif hid == HK_CANCEL:
            self.cancel()
        elif hid == HK_CLIPBOARD:
            self.type_clipboard()

    def _on_hotkey_failed(self, names) -> None:
        self.editor.notify(f"Atalho(s) {', '.join(names)} em uso por outro programa — use os botões",
                           "warning", 8000)

    def _on_job_event(self, job, kind: JobEvent, message: str) -> None:
        if job is not self.job:
            return  # evento de uma digitação já encerrada
        if kind is JobEvent.FINISHED and self.phase is Phase.TYPING:
            self._finish()
        elif kind is JobEvent.AUTO_PAUSED and self.phase is Phase.TYPING:
            self.pause(message, warn=True)
            if self.cfg.sound:
                system.play_sound("warning")
        elif kind is JobEvent.FAILED:
            self.pause(f"Erro ao digitar: {message}", warn=True)

    # ------------------------------------------------------------------ saída
    def shutdown(self) -> None:
        if self.job is not None:
            self.job.cancel()
        self.hotkeys.stop()
        if self.editor.isVisible():
            self.cfg.editor_geometry = bytes(self.editor.saveGeometry().toBase64()).decode()
        if self.player.isVisible():
            self.cfg.player_geometry = f"{self.player.x()},{self.player.y()}"
        self.cfg.draft = self.editor.get_text()
        save_config(self.cfg)
        self.player.close()
        log.info("Encerrado")
        self.qapp.quit()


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


def _excepthook(exc_type, exc, tb) -> None:
    log.error("Erro não tratado", exc_info=(exc_type, exc, tb))
    if QApplication.instance() is not None:
        QMessageBox.critical(None, APP_NAME,
                             f"Ocorreu um erro inesperado:\n\n{exc}\n\nDetalhes em: {log_file()}")


def create_app(argv=None):
    """Cria ``QApplication`` e o controlador (sem mostrar a janela)."""
    system.set_app_user_model_id(APP_ID)
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    qapp = QApplication.instance() or QApplication(argv or sys.argv)
    qapp.setApplicationName(APP_NAME)
    qapp.setApplicationVersion(__version__)
    qapp.setWindowIcon(icons.app_icon())
    qapp.setQuitOnLastWindowClosed(False)
    return qapp, App(qapp)


def main() -> None:
    setup_logging()
    sys.excepthook = _excepthook
    qapp, app = create_app()
    app.show()
    sys.exit(qapp.exec())


if __name__ == "__main__":
    main()
