"""Utilitários de janela e sistema."""

import ctypes
import ctypes.wintypes as wt
import logging
from typing import Optional, Tuple

from ._dll import (
    DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD, GA_ROOT,
    GWL_EXSTYLE, SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SPI_GETWORKAREA,
    WS_EX_NOACTIVATE, dwmapi, user32,
)

log = logging.getLogger(__name__)


def enable_dpi_awareness() -> None:
    """Deixa a interface nítida em telas com escala (125%, 150%...)."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()


def foreground_window() -> Optional[int]:
    return user32.GetForegroundWindow()


def toplevel_handle(widget_hwnd: int) -> int:
    """Handle da janela de nível superior que contém o widget do Tk."""
    return user32.GetAncestor(widget_hwnd, GA_ROOT)


def set_no_activate(hwnd: int, enabled: bool) -> None:
    """Liga/desliga ``WS_EX_NOACTIVATE``: clicar na janela não rouba o foco."""
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style = style | WS_EX_NOACTIVATE if enabled else style & ~WS_EX_NOACTIVATE
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ctypes.c_long(style).value)


def cursor_in_corner() -> bool:
    """Mouse no canto superior esquerdo da área virtual (gesto de failsafe)."""
    pt = wt.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return (pt.x <= user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
            and pt.y <= user32.GetSystemMetrics(SM_YVIRTUALSCREEN))


def work_area() -> Tuple[int, int, int, int]:
    """Área útil da tela principal (sem a barra de tarefas): esq, topo, dir, base."""
    rect = wt.RECT()
    user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right, rect.bottom


def system_prefers_dark() -> bool:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return value == 0
    except OSError:
        return False


def set_dark_title_bar(hwnd: int, dark: bool) -> None:
    """Barra de título escura/clara (Windows 10 20H1+ e Windows 11)."""
    if dwmapi is None:
        return
    value = ctypes.c_int(1 if dark else 0)
    for attr in (DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD):
        if dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)) == 0:
            return
    log.debug("Barra de título escura não suportada neste Windows.")


def play_sound(kind: str = "done") -> None:
    """Som do sistema: ``done`` (concluído) ou ``warning`` (pausa automática)."""
    try:
        import winsound
        flag = winsound.MB_ICONEXCLAMATION if kind == "warning" else winsound.MB_OK
        winsound.MessageBeep(flag)
    except (ImportError, RuntimeError):
        pass


def set_app_user_model_id(app_id: str) -> None:
    """Faz a barra de tarefas agrupar e mostrar o ícone do app (e não o do Python)."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ctypes.c_wchar_p(app_id))
    except (AttributeError, OSError):
        pass
