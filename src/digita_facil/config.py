"""Configurações persistentes do usuário (``%APPDATA%/DigitaFacil``)."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any, Dict, List, Optional

from .engine import TypingSettings

log = logging.getLogger(__name__)

ENV_HOME = "DIGITA_FACIL_HOME"
MAX_HISTORY = 10
MAX_HISTORY_CHARS = 100_000  # textos maiores não entram no histórico


def data_dir() -> Path:
    """Pasta de dados do app. Pode ser trocada pela variável ``DIGITA_FACIL_HOME``."""
    custom = os.environ.get(ENV_HOME)
    if custom:
        return Path(custom)
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return Path(base) / "DigitaFacil"


def config_path() -> Path:
    return data_dir() / "config.json"


@dataclass
class AppConfig:
    typing: TypingSettings = field(default_factory=TypingSettings)
    speed_preset: str = "natural"     # lenta | natural | rapida | turbo | custom
    countdown: int = 5                # segundos antes de começar
    resume_countdown: int = 2         # segundos antes de continuar após pausa
    theme: str = "system"             # system | light | dark
    show_advanced: bool = False
    sound: bool = True                # avisos sonoros (concluído / pausa automática)
    editor_geometry: str = ""
    player_geometry: str = ""
    draft: str = ""
    history: List[str] = field(default_factory=list)  # mais recente primeiro

    def add_history(self, text: str) -> None:
        """Guarda ``text`` no topo do histórico, sem duplicar."""
        if not text.strip() or len(text) > MAX_HISTORY_CHARS:
            return
        self.history = [text] + [h for h in self.history if h != text]
        del self.history[MAX_HISTORY:]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppConfig":
        """Cria a configuração ignorando chaves desconhecidas ou de tipo errado."""
        cfg = cls()
        if not isinstance(data, dict):
            return cfg
        _merge(cfg.typing, data.get("typing", {}))
        _merge(cfg, {k: v for k, v in data.items() if k != "typing"})
        cfg.history = [h for h in cfg.history if isinstance(h, str)][:MAX_HISTORY]
        return cfg


def _merge(target, data: Dict[str, Any]) -> None:
    if not isinstance(data, dict):
        return
    for f in fields(target):
        if f.name not in data:
            continue
        current, value = getattr(target, f.name), data[f.name]
        if isinstance(current, bool):
            ok = isinstance(value, bool)
        elif isinstance(current, int):
            ok = isinstance(value, int) and not isinstance(value, bool)
        elif isinstance(current, (str, list)):
            ok = isinstance(value, type(current))
        else:
            ok = False
        if ok:
            setattr(target, f.name, value)


def load_config(path: Optional[Path] = None) -> AppConfig:
    path = path or config_path()
    try:
        with open(path, encoding="utf-8") as f:
            return AppConfig.from_dict(json.load(f))
    except FileNotFoundError:
        return AppConfig()
    except (OSError, ValueError):
        log.warning("Configuração inválida em %s; usando padrões.", path, exc_info=True)
        return AppConfig()


def save_config(cfg: AppConfig, path: Optional[Path] = None) -> None:
    """Grava de forma atômica (arquivo temporário + rename)."""
    path = path or config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg.to_dict(), f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except OSError:
        log.exception("Não foi possível salvar a configuração em %s", path)
