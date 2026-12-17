"""Atalhos de teclado globais (funcionam com qualquer janela em foco)."""

import ctypes
import ctypes.wintypes as wt
import logging
import threading
from typing import Callable, Dict, List, Tuple

from ._dll import MOD_NOREPEAT, WM_HOTKEY, WM_QUIT, kernel32, user32

log = logging.getLogger(__name__)


class HotkeyListener(threading.Thread):
    """Registra atalhos com ``RegisterHotKey`` numa thread com laço de mensagens.

    ``bindings`` mapeia ``id -> (tecla_virtual, nome_legível)``. Os callbacks são
    chamados na thread do listener: quem usa deve repassar para a thread da UI.
    """

    def __init__(self, bindings: Dict[int, Tuple[int, str]],
                 on_hotkey: Callable[[int], None],
                 on_register_failed: Callable[[List[str]], None]):
        super().__init__(name="hotkeys", daemon=True)
        self._bindings = bindings
        self._on_hotkey = on_hotkey
        self._on_register_failed = on_register_failed
        self._thread_id = None
        self._ready = threading.Event()

    def run(self) -> None:
        self._thread_id = kernel32.GetCurrentThreadId()
        failed = []
        for hid, (vk, name) in self._bindings.items():
            if not user32.RegisterHotKey(None, hid, MOD_NOREPEAT, vk):
                failed.append(name)
        self._ready.set()
        if failed:
            log.warning("Atalhos não registrados: %s", failed)
            self._on_register_failed(failed)

        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                self._on_hotkey(int(msg.wParam))

        for hid in self._bindings:
            user32.UnregisterHotKey(None, hid)

    def stop(self) -> None:
        self._ready.wait(1)
        if self._thread_id:
            user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
