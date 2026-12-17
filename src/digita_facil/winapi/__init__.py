"""Integração com o Windows: envio de teclas, atalhos globais e janelas."""

from typing import Optional

from . import keyboard, system
from ._dll import VK_F7, VK_F8, VK_F9
from .hotkeys import HotkeyListener


class WindowsBackend:
    """Implementação de :class:`digita_facil.engine.InputBackend` para Windows."""

    def send_char(self, ch: str, *, shift_enter: bool = False, vk_mode: bool = False) -> None:
        keyboard.send_char(ch, shift_enter=shift_enter, vk_mode=vk_mode)

    def send_backspace(self) -> None:
        keyboard.send_backspace()

    def foreground_window(self) -> Optional[int]:
        return system.foreground_window()

    def modifiers_down(self) -> bool:
        return keyboard.modifiers_down()

    def cursor_in_corner(self) -> bool:
        return system.cursor_in_corner()


__all__ = ["HotkeyListener", "WindowsBackend", "VK_F7", "VK_F8", "VK_F9", "keyboard", "system"]
