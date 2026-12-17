"""Variáveis Tk das opções, compartilhadas entre editor e player."""

from __future__ import annotations

import tkinter as tk
from typing import Callable

from ..config import AppConfig
from ..engine import SPEED_PRESETS, TypingSettings

PRESET_LABELS = (
    ("lenta", "Lenta"),
    ("natural", "Natural"),
    ("rapida", "Rápida"),
    ("turbo", "Turbo"),
)


def _safe_int(var: tk.Variable, default: int, maximum: int) -> int:
    try:
        return max(0, min(int(var.get()), maximum))
    except (tk.TclError, ValueError):
        return default


class SettingsModel:
    def __init__(self, root: tk.Misc, cfg: AppConfig, on_change: Callable[[], None]):
        t = cfg.typing
        self._on_change = on_change
        self._syncing = False
        self.preset = tk.StringVar(root, cfg.speed_preset)
        self.delay = tk.IntVar(root, t.delay_ms)
        self.countdown = tk.IntVar(root, cfg.countdown)
        self.resume_countdown = tk.IntVar(root, cfg.resume_countdown)
        self.humanize = tk.BooleanVar(root, t.humanize)
        self.shift_enter = tk.BooleanVar(root, t.shift_enter)
        self.skip_indent = tk.BooleanVar(root, t.skip_indent)
        self.vk_mode = tk.BooleanVar(root, t.vk_mode)
        self.failsafe = tk.BooleanVar(root, t.failsafe)
        self.typos = tk.BooleanVar(root, t.typos)
        self.sound = tk.BooleanVar(root, cfg.sound)

        self.preset.trace_add("write", self._preset_changed)
        self.delay.trace_add("write", self._delay_changed)
        for var in (self.humanize, self.shift_enter, self.skip_indent, self.vk_mode,
                    self.failsafe, self.typos, self.countdown, self.resume_countdown):
            var.trace_add("write", lambda *_: self._on_change())
        self._delay_changed()

    # ------------------------------------------------------------ presets
    def _preset_changed(self, *_):
        if self._syncing:
            return
        value = SPEED_PRESETS.get(self.preset.get())
        if value is not None and self.delay_ms != value:
            self._syncing = True
            self.delay.set(value)
            self._syncing = False
        self._on_change()

    def _delay_changed(self, *_):
        if self._syncing:
            return
        delay = self.delay_ms
        match = next((name for name, ms in SPEED_PRESETS.items() if ms == delay), "custom")
        if self.preset.get() != match:
            self._syncing = True
            self.preset.set(match)
            self._syncing = False
        self._on_change()

    # ------------------------------------------------------------ leitura
    @property
    def delay_ms(self) -> int:
        return _safe_int(self.delay, SPEED_PRESETS["natural"], 2000)

    def countdown_secs(self) -> int:
        return _safe_int(self.countdown, 5, 60)

    def resume_secs(self) -> int:
        return _safe_int(self.resume_countdown, 2, 30)

    def typing_settings(self) -> TypingSettings:
        settings = TypingSettings()
        self.apply_to(settings)
        return settings

    def apply_to(self, s: TypingSettings) -> None:
        """Atualiza ``s`` no lugar (permite mudar a velocidade durante a digitação)."""
        s.delay_ms = self.delay_ms
        s.humanize = bool(self.humanize.get())
        s.shift_enter = bool(self.shift_enter.get())
        s.skip_indent = bool(self.skip_indent.get())
        s.vk_mode = bool(self.vk_mode.get())
        s.failsafe = bool(self.failsafe.get())
        s.typos = bool(self.typos.get())

    def speed_description(self) -> str:
        delay = self.delay_ms
        if delay == 0:
            return "velocidade máxima"
        cps = 1000 / delay
        return f"≈ {cps:.0f} caracteres/s · {cps * 12:.0f} palavras/min"

    def store(self, cfg: AppConfig) -> None:
        self.apply_to(cfg.typing)
        cfg.speed_preset = self.preset.get()
        cfg.countdown = self.countdown_secs()
        cfg.resume_countdown = self.resume_secs()
        cfg.sound = bool(self.sound.get())
