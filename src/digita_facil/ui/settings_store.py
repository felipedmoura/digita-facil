"""Estado das opções compartilhado entre as janelas, com notificação de mudanças."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal

from ..config import AppConfig
from ..engine import SPEED_PRESETS, TypingSettings

SPEED_OPTIONS = (
    ("lenta", "Lenta"),
    ("natural", "Natural"),
    ("rapida", "Rápida"),
    ("turbo", "Turbo"),
)

THEME_OPTIONS = (
    ("system", "Sistema"),
    ("light", "Claro"),
    ("dark", "Escuro"),
)


class SettingsStore(QObject):
    """Envolve :class:`AppConfig`.

    ``cfg.typing`` é o mesmo objeto lido pela digitação em andamento, então
    mudanças (ex.: velocidade) valem na hora.
    """

    changed = Signal()
    theme_changed = Signal()

    def __init__(self, cfg: AppConfig):
        super().__init__()
        self.cfg = cfg

    @property
    def typing(self) -> TypingSettings:
        return self.cfg.typing

    # ------------------------------------------------------------ velocidade
    def set_preset(self, name: str) -> None:
        if name in SPEED_PRESETS:
            self.cfg.speed_preset = name
            self.cfg.typing.delay_ms = SPEED_PRESETS[name]
            self.changed.emit()

    def set_delay(self, ms: int) -> None:
        ms = max(0, min(int(ms), 2000))
        self.cfg.typing.delay_ms = ms
        self.cfg.speed_preset = next((n for n, v in SPEED_PRESETS.items() if v == ms), "custom")
        self.changed.emit()

    def speed_description(self) -> str:
        delay = self.cfg.typing.delay_ms
        if delay == 0:
            return "Velocidade máxima"
        cps = 1000 / delay
        return f"≈ {cps:.0f} caracteres por segundo · {cps * 12:.0f} palavras/min"

    # ------------------------------------------------------------ demais opções
    def set_typing(self, name: str, value) -> None:
        setattr(self.cfg.typing, name, value)
        self.changed.emit()

    def set_option(self, name: str, value) -> None:
        setattr(self.cfg, name, value)
        self.changed.emit()
        if name == "theme":
            self.theme_changed.emit()

    def reset(self) -> None:
        """Volta as opções de digitação aos padrões (mantém tema, histórico e rascunho)."""
        defaults = AppConfig()
        for field in vars(defaults.typing):
            setattr(self.cfg.typing, field, getattr(defaults.typing, field))
        self.cfg.speed_preset = defaults.speed_preset
        self.cfg.countdown = defaults.countdown
        self.cfg.resume_countdown = defaults.resume_countdown
        self.cfg.sound = defaults.sound
        self.changed.emit()
