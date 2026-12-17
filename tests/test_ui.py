"""Teste de fumaça da interface (Windows + PySide6), sem digitar de verdade."""

import sys
import time

import pytest

pytest.importorskip("PySide6")
pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="interface depende do Windows")


class FakeBackend:
    def __init__(self):
        self.out = []

    def send_char(self, ch, **_):
        self.out.append(ch)

    def send_backspace(self):
        self.out.pop()

    def foreground_window(self):
        return 1

    def modifiers_down(self):
        return False

    def cursor_in_corner(self):
        return False


@pytest.fixture
def ui(tmp_path, monkeypatch):
    monkeypatch.setenv("DIGITA_FACIL_HOME", str(tmp_path))
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from digita_facil.app import create_app

    qapp, app = create_app([])
    app.backend = FakeBackend()
    app.show()
    yield qapp, app
    if app.job is not None:
        app.job.cancel()
    app.hotkeys.stop()
    app.editor.hide()
    app.player.hide()


def pump(qapp, timeout, until):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        qapp.processEvents()
        if until():
            return True
        time.sleep(0.005)
    return False


def test_full_flow(ui):
    from digita_facil.ui.phase import Phase

    qapp, app = ui
    app.editor.set_text("Olá, ação ✓")
    app.cfg.countdown = 0
    app.store.set_preset("turbo")
    app.cfg.typing.humanize = False
    app.start()
    assert app.player.isVisible() and not app.editor.isVisible()
    assert pump(qapp, 5, lambda: app.phase is Phase.DONE)
    assert "".join(app.backend.out) == "Olá, ação ✓"
    app.cancel()  # no fim, F9 volta ao editor
    assert app.phase is Phase.EDITING and app.editor.isVisible()
    assert app.cfg.history[0] == "Olá, ação ✓"


def test_empty_text_does_not_start(ui):
    from digita_facil.ui.phase import Phase

    _, app = ui
    app.editor.set_text("   ")
    app.start()
    assert app.phase is Phase.EDITING and not app.player.isVisible()


def test_theme_toggle(ui):
    from digita_facil.ui import theme

    _, app = ui
    before = theme.current().name
    app.toggle_theme()
    assert theme.current().name != before
    assert app.cfg.theme == theme.current().name
