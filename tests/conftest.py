import threading
from typing import List, Optional

import pytest


class FakeBackend:
    """Backend de teste: registra o que seria digitado."""

    def __init__(self):
        self.typed: List[str] = []
        self.calls: List[tuple] = []
        self.foreground: Optional[int] = 100
        self.corner = False
        self.modifiers = False
        self.lock = threading.Lock()

    def send_char(self, ch, *, shift_enter=False, vk_mode=False):
        with self.lock:
            self.typed.append(ch)
            self.calls.append((ch, shift_enter, vk_mode))

    def send_backspace(self):
        with self.lock:
            self.typed.pop()
            self.calls.append(("<BS>", False, False))

    def foreground_window(self):
        return self.foreground

    def modifiers_down(self):
        return self.modifiers

    def cursor_in_corner(self):
        return self.corner

    @property
    def output(self) -> str:
        with self.lock:
            return "".join(self.typed)


class EventLog:
    def __init__(self):
        self.events = []
        self.changed = threading.Condition()

    def __call__(self, kind, message):
        with self.changed:
            self.events.append((kind, message))
            self.changed.notify_all()

    def wait_for(self, kind, timeout=5.0):
        with self.changed:
            ok = self.changed.wait_for(lambda: any(k is kind for k, _ in self.events), timeout)
        assert ok, f"evento {kind} não recebido; eventos: {self.events}"
        return next(m for k, m in self.events if k is kind)


@pytest.fixture
def backend():
    return FakeBackend()


@pytest.fixture
def events():
    return EventLog()
