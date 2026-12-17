"""Motor de digitação, independente de plataforma.

Um :class:`TypingJob` digita um texto numa thread própria, caractere a
caractere, através de um :class:`InputBackend`. Pode ser pausado, retomado,
reposicionado (com pausa) e cancelado a qualquer momento.
"""

from __future__ import annotations

import bisect
import logging
import random
import threading
import time
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional, Protocol

log = logging.getLogger(__name__)

#: Presets de velocidade: nome -> intervalo base entre teclas (ms).
SPEED_PRESETS = {
    "lenta": 110,
    "natural": 55,
    "rapida": 22,
    "turbo": 4,
}

_KEYBOARD_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm")
_NEIGHBORS = {
    ch: row[max(0, i - 1):i] + row[i + 1:i + 2]
    for row in _KEYBOARD_ROWS for i, ch in enumerate(row)
}


class InputBackend(Protocol):
    def send_char(self, ch: str, *, shift_enter: bool = False, vk_mode: bool = False) -> None: ...
    def send_backspace(self) -> None: ...
    def foreground_window(self) -> Optional[int]: ...
    def modifiers_down(self) -> bool: ...
    def cursor_in_corner(self) -> bool: ...


@dataclass
class TypingSettings:
    delay_ms: int = SPEED_PRESETS["natural"]
    humanize: bool = True
    shift_enter: bool = False
    skip_indent: bool = False
    vk_mode: bool = False
    failsafe: bool = True
    typos: bool = False


class JobEvent(Enum):
    FINISHED = "finished"
    AUTO_PAUSED = "auto_paused"
    FAILED = "failed"


EventCallback = Callable[[JobEvent, str], None]

_WAIT = object()  # sentinela: aguardar sem pausar (ex.: modificador pressionado)


def normalize_text(text: str) -> str:
    """Unifica quebras de linha (``\\r\\n`` e ``\\r`` viram ``\\n``)."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def estimate_seconds(chars: int, settings: TypingSettings) -> float:
    """Estimativa do tempo para digitar ``chars`` caracteres."""
    seconds = chars * settings.delay_ms / 1000
    return seconds * 1.2 if settings.humanize else seconds


def format_duration(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


class TypingJob:
    """Digitação de um texto em segundo plano."""

    POLL_INTERVAL = 0.05
    MODIFIER_POLL = 0.03
    TYPO_RATE = 0.03  # chance de errar uma letra quando "simular erros" está ligado

    def __init__(self, text: str, settings: TypingSettings, backend: InputBackend,
                 on_event: EventCallback, *, own_window: Optional[int] = None,
                 rng: Optional[random.Random] = None):
        self.text = text
        self.settings = settings
        self._backend = backend
        self._on_event = on_event
        self._own_window = own_window
        self._rng = rng or random.Random()
        self._pos = 0
        self._run = threading.Event()
        self._cancel = threading.Event()
        self._lock = threading.Lock()
        self._thread = threading.Thread(target=self._main, name="typing-job", daemon=True)

    # ------------------------------------------------------------------ estado
    @property
    def pos(self) -> int:
        return self._pos

    @property
    def total(self) -> int:
        return len(self.text)

    @property
    def remaining(self) -> int:
        return len(self.text) - self._pos

    @property
    def running(self) -> bool:
        return self._run.is_set() and not self._cancel.is_set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    # ------------------------------------------------------------------ controle
    def resume(self) -> None:
        if self._thread.ident is None and not self._cancel.is_set():
            self._thread.start()
        self._run.set()

    def pause(self) -> None:
        """Pausa e espera o caractere em andamento terminar."""
        self._run.clear()
        with self._lock:
            pass

    def cancel(self) -> None:
        self._cancel.set()
        self._run.set()  # acorda a thread para ela encerrar

    def seek(self, pos: int) -> None:
        """Muda o ponto de onde a digitação continua. Exige a tarefa pausada."""
        with self._lock:
            if self._run.is_set():
                raise RuntimeError("Pause a digitação antes de mudar a posição.")
            self._pos = max(0, min(pos, len(self.text)))

    def join(self, timeout: Optional[float] = None) -> None:
        if self._thread.ident is not None:
            self._thread.join(timeout)

    # ------------------------------------------------------------------ thread
    def _main(self) -> None:
        try:
            if self._type_all():
                self._on_event(JobEvent.FINISHED, "")
        except Exception as exc:  # noqa: BLE001 - reportar qualquer falha à UI
            log.exception("Falha durante a digitação")
            self._run.clear()
            self._on_event(JobEvent.FAILED, str(exc))

    def _type_all(self) -> bool:
        expected = None
        line_start = True
        while not self._cancel.is_set():
            if not self._run.wait(self.POLL_INTERVAL) or self._cancel.is_set():
                continue

            typed = None
            with self._lock:
                if not self._run.is_set():
                    continue
                if self._pos >= len(self.text):
                    return True
                if self._pos != expected:  # início ou retomada em outro ponto
                    line_start = self._pos == 0 or self.text[self._pos - 1] == "\n"

                blocked = self._blocked_reason()
                if blocked is None:
                    typed = self.text[self._pos]
                    self._type_char(typed, line_start)
                    if typed == "\n":
                        line_start = True
                    elif typed not in " \t":
                        line_start = False
                    self._pos += 1
                    expected = self._pos

            if blocked is _WAIT:
                self._cancel.wait(self.MODIFIER_POLL)
            elif blocked is not None:
                self._run.clear()
                self._on_event(JobEvent.AUTO_PAUSED, blocked)
            else:
                delay = self.delay_after(typed)
                if delay > 0:
                    self._cancel.wait(delay)
        return False

    def _blocked_reason(self):
        if self.settings.failsafe and self._backend.cursor_in_corner():
            return "Mouse no canto superior esquerdo da tela (failsafe)."
        fg = self._backend.foreground_window()
        if self._own_window and fg and fg == self._own_window:
            return "A janela do Digita Fácil estava em foco. Clique onde o texto deve ser digitado."
        if self._backend.modifiers_down():
            return _WAIT  # evita que a letra vire atalho (Ctrl+letra, Win+letra...)
        return None

    def _type_char(self, ch: str, line_start: bool) -> None:
        s = self.settings
        if s.skip_indent and line_start and ch in " \t":
            return
        if s.typos:
            wrong = self._typo_for(ch)
            if wrong:
                # Erra uma tecla vizinha, "percebe" e corrige. A sequência é
                # feita inteira dentro do lock para uma pausa nunca deixar o erro.
                self._backend.send_char(wrong, shift_enter=s.shift_enter, vk_mode=s.vk_mode)
                time.sleep(min(0.35, 0.12 + s.delay_ms / 1000 * self._rng.uniform(1.5, 3)))
                self._backend.send_backspace()
                time.sleep(min(0.2, 0.04 + s.delay_ms / 1000 * self._rng.uniform(0.5, 1.5)))
        self._backend.send_char(ch, shift_enter=s.shift_enter, vk_mode=s.vk_mode)

    def _typo_for(self, ch: str) -> Optional[str]:
        neighbors = _NEIGHBORS.get(ch.lower())
        if not neighbors or self._rng.random() >= self.TYPO_RATE:
            return None
        wrong = self._rng.choice(neighbors)
        return wrong.upper() if ch.isupper() else wrong

    def delay_after(self, ch: str) -> float:
        """Intervalo (s) depois de digitar ``ch``."""
        s = self.settings
        delay = s.delay_ms / 1000
        if not s.humanize:
            return delay
        rng = self._rng
        delay *= rng.uniform(0.5, 1.6)
        if ch in ".!?":
            delay += rng.uniform(0.15, 0.4)
        elif ch in ",;:":
            delay += rng.uniform(0.05, 0.15)
        elif ch == "\n":
            delay += rng.uniform(0.2, 0.5)
        return delay


class AstralIndex:
    """Converte posições Python <-> índices do widget Text do Tk.

    O Tk 8.6 conta caracteres fora do BMP (ex.: emojis) como dois; sem esta
    correção, a visualização se desalinha depois de um emoji.
    """

    def __init__(self, text: str, enabled: bool = True):
        self._astral = [i for i, ch in enumerate(text) if ord(ch) > 0xFFFF] if enabled else []

    def to_tk(self, pos: int) -> int:
        return pos + bisect.bisect_left(self._astral, pos)

    def from_tk(self, offset: int) -> int:
        pos = offset
        for i, astral_pos in enumerate(self._astral):
            if astral_pos + i < offset:
                pos -= 1
            else:
                break
        return pos
