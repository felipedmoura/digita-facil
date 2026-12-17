"""Envio de teclas via ``SendInput``.

O modo padrão usa ``KEYEVENTF_UNICODE``: qualquer caractere (acentos, símbolos,
emojis) é entregue independentemente do layout de teclado. O modo de
compatibilidade simula as teclas físicas, para programas que ignoram eventos
Unicode (alguns jogos, acessos remotos e máquinas virtuais).
"""

import ctypes

from ._dll import (
    INPUT, INPUT_KEYBOARD, KEYBDINPUT, KEYEVENTF_KEYUP, KEYEVENTF_UNICODE,
    VK_BACK, VK_CAPITAL, VK_CONTROL, VK_LWIN, VK_MENU, VK_RETURN, VK_RWIN,
    VK_SHIFT, VK_TAB, user32,
)

_MODIFIERS = (VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN)


def _key(vk: int = 0, scan: int = 0, flags: int = 0) -> INPUT:
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.ki = KEYBDINPUT(vk, scan, flags, 0, 0)
    return inp


def _send(inputs) -> None:
    arr = (INPUT * len(inputs))(*inputs)
    user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))


def press_vk(vk: int, modifiers=()) -> None:
    """Pressiona e solta uma tecla virtual, com modificadores opcionais."""
    seq = [_key(m) for m in modifiers]
    seq += [_key(vk), _key(vk, flags=KEYEVENTF_KEYUP)]
    seq += [_key(m, flags=KEYEVENTF_KEYUP) for m in reversed(modifiers)]
    _send(seq)


def type_unicode(ch: str) -> None:
    """Digita um caractere como evento Unicode (suporta pares substitutos)."""
    raw = ch.encode("utf-16-le")
    seq = []
    for i in range(0, len(raw), 2):
        unit = int.from_bytes(raw[i:i + 2], "little")
        seq.append(_key(0, unit, KEYEVENTF_UNICODE))
        seq.append(_key(0, unit, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP))
    _send(seq)


def _foreground_layout():
    tid = user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), None)
    return user32.GetKeyboardLayout(tid)


def _type_with_virtual_key(ch: str) -> bool:
    if ord(ch) > 0xFFFF:
        return False
    res = user32.VkKeyScanExW(ch, _foreground_layout())
    if res == -1:
        return False
    vk, shift_state = res & 0xFF, (res >> 8) & 0xFF
    if shift_state not in (0, 1):  # exige Ctrl/AltGr: deixa para o modo Unicode
        return False
    shift = bool(shift_state & 1)
    if ch.isalpha() and user32.GetKeyState(VK_CAPITAL) & 1:
        shift = not shift
    press_vk(vk, (VK_SHIFT,) if shift else ())
    return True


def send_char(ch: str, *, shift_enter: bool = False, vk_mode: bool = False) -> None:
    """Digita um caractere na janela em foco."""
    if ch == "\n":
        press_vk(VK_RETURN, (VK_SHIFT,) if shift_enter else ())
    elif ch == "\t":
        press_vk(VK_TAB)
    elif not (vk_mode and _type_with_virtual_key(ch)):
        type_unicode(ch)


def send_backspace() -> None:
    press_vk(VK_BACK)


def modifiers_down() -> bool:
    """``True`` se o usuário estiver segurando Shift, Ctrl, Alt ou Win."""
    return any(user32.GetAsyncKeyState(k) & 0x8000 for k in _MODIFIERS)
