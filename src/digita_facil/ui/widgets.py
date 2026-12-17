"""Componentes visuais reutilizáveis."""

from __future__ import annotations

import math
import time
from typing import Iterable, Optional, Tuple

from PySide6.QtCore import (
    Property, QEasingCurve, QPoint, QPropertyAnimation, QRectF, QSize, Qt, QTimer, Signal,
)
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractButton, QButtonGroup, QFrame, QGraphicsDropShadowEffect, QGraphicsOpacityEffect,
    QHBoxLayout, QLabel, QMenu, QPushButton, QSizePolicy, QToolButton, QVBoxLayout, QWidget,
)

from . import icons, theme


# --------------------------------------------------------------------------- helpers
def label(text: str = "", role: Optional[str] = None, wrap: bool = False, name: str = "") -> QLabel:
    lbl = QLabel(text)
    if role:
        lbl.setProperty("role", role)
    if name:
        lbl.setObjectName(name)
    lbl.setWordWrap(wrap)
    return lbl


def button(text: str, variant: str = "", size: str = "", icon: str = "", icon_role: str = "") -> QPushButton:
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    if variant:
        b.setProperty("variant", variant)
    if size:
        b.setProperty("size", size)
    if icon:
        role = icon_role or {"primary": "accent_text", "danger": "danger"}.get(variant, "text2")
        icons.bind(b, icon, role, 16)
    return b


def icon_button(name: str, tooltip: str, size: int = 18) -> QToolButton:
    b = QToolButton()
    b.setProperty("variant", "icon")
    b.setCursor(Qt.PointingHandCursor)
    b.setToolTip(tooltip)
    b.setIconSize(QSize(size, size))
    icons.bind(b, name, "text2", size)
    return b


def divider() -> QFrame:
    d = QFrame()
    d.setObjectName("divider")
    return d


def add_shadow(widget: QWidget, blur: int = 28, dy: int = 6, strength: float = 1.0) -> None:
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, dy)
    color = theme.current().shadow()
    color.setAlpha(int(color.alpha() * strength))
    effect.setColor(color)
    widget.setGraphicsEffect(effect)
    widget._shadow_strength = strength  # type: ignore[attr-defined]


def refresh_shadows(root: QWidget) -> None:
    for w in [root, *root.findChildren(QWidget)]:
        effect = w.graphicsEffect()
        if isinstance(effect, QGraphicsDropShadowEffect):
            color = theme.current().shadow()
            color.setAlpha(int(color.alpha() * getattr(w, "_shadow_strength", 1.0)))
            effect.setColor(color)


def make_menu(parent: QWidget) -> QMenu:
    menu = QMenu(parent)
    menu.setWindowFlags(menu.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
    menu.setAttribute(Qt.WA_TranslucentBackground)
    return menu


def blend(a: str, b: str, t: float) -> QColor:
    ca, cb = QColor(a), QColor(b)
    return QColor(round(ca.red() + (cb.red() - ca.red()) * t),
                  round(ca.green() + (cb.green() - ca.green()) * t),
                  round(ca.blue() + (cb.blue() - ca.blue()) * t))


# --------------------------------------------------------------------------- containers
class Card(QFrame):
    def __init__(self, parent=None, shadow: bool = True, name: str = "card"):
        super().__init__(parent)
        self.setObjectName(name)
        if shadow:
            add_shadow(self, blur=24, dy=4, strength=0.8)


class Kbd(QLabel):
    """Tecla de atalho desenhada como uma tecla."""

    def __init__(self, key: str, parent=None):
        super().__init__(key, parent)
        self.setProperty("role", "kbd")
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)


def shortcut_hint(key: str, text: str) -> QWidget:
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(6)
    lay.addWidget(Kbd(key), 0, Qt.AlignVCenter)
    if text:
        lay.addWidget(label(text, "muted"), 0, Qt.AlignVCenter)
    return w


# --------------------------------------------------------------------------- toggle
class ToggleSwitch(QAbstractButton):
    """Interruptor liga/desliga com animação."""

    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(42, 24)
        self._pos = 1.0 if checked else 0.0
        self.setChecked(checked)
        self._anim = QPropertyAnimation(self, b"knob", self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)

    def _get_knob(self) -> float:
        return self._pos

    def _set_knob(self, value: float) -> None:
        self._pos = value
        self.update()

    knob = Property(float, _get_knob, _set_knob)

    def set_checked_silently(self, value: bool) -> None:
        self.blockSignals(True)
        self.setChecked(value)
        self.blockSignals(False)
        self._pos = 1.0 if value else 0.0
        self.update()

    def _animate(self, on: bool) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if on else 0.0)
        self._anim.start()

    def sizeHint(self) -> QSize:
        return QSize(42, 24)

    def paintEvent(self, _event) -> None:
        p = theme.current()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        track = blend(p.border_strong, p.accent, self._pos)
        if not self.isEnabled():
            track.setAlpha(110)
        painter.setPen(Qt.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        d = h - 6
        x = 3 + self._pos * (w - d - 6)
        painter.setBrush(QColor(0, 0, 0, 40))
        painter.drawEllipse(QRectF(x, 4, d, d))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(QRectF(x, 3, d, d))


# --------------------------------------------------------------------------- segmented
class SegmentedControl(QFrame):
    """Opções exclusivas em formato de pílula."""

    changed = Signal(str)

    def __init__(self, options: Iterable[Tuple[str, str]], parent=None, compact: bool = False):
        super().__init__(parent)
        self.setObjectName("segmented")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.setSpacing(2)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons = {}
        for value, text in options:
            b = QPushButton(text)
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            if compact:
                b.setStyleSheet("padding: 5px 10px;")
            self._group.addButton(b)
            self._buttons[value] = b
            lay.addWidget(b)
            b.clicked.connect(lambda _=False, v=value: self.changed.emit(v))

    def set_value(self, value: str) -> None:
        """Marca ``value``; um valor desconhecido (ex.: "custom") desmarca todos."""
        target = self._buttons.get(value)
        if target is not None:
            target.setChecked(True)
            return
        self._group.setExclusive(False)
        for b in self._buttons.values():
            b.setChecked(False)
        self._group.setExclusive(True)


# --------------------------------------------------------------------------- status
class StatusChip(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)

    def set_state(self, text: str, fg: str, bg: str) -> None:
        self.setText(f'<span style="color:{fg}">●</span>&nbsp; {text}')
        self.setStyleSheet(f"QLabel {{ background: {bg}; color: {fg}; border-radius: 12px;"
                           f" padding: 4px 12px 4px 10px; font-weight: 600; font-size: 9pt; }}")


class Banner(QFrame):
    """Mensagem destacada com ícone (informação ou alerta)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 9, 12, 9)
        lay.setSpacing(10)
        self.icon = QLabel()
        self.icon.setFixedSize(18, 18)
        self.text = QLabel()
        self.text.setWordWrap(True)
        lay.addWidget(self.icon, 0, Qt.AlignTop)
        lay.addWidget(self.text, 1)

    def show_message(self, text: str, kind: str = "info") -> None:
        p = theme.current()
        fg, bg, name = {
            "warning": (p.warning, p.warning_soft, "alert"),
            "success": (p.success, p.success_soft, "check"),
        }.get(kind, (p.accent, p.accent_soft, "info"))
        self.setStyleSheet(f"QFrame {{ background: {bg}; border-radius: 10px; }}"
                           f"QLabel {{ background: transparent; color: {fg}; font-weight: 500; }}")
        self.icon.setPixmap(icons.pixmap(name, fg, 18))
        self.text.setText(text)
        self.show()


# --------------------------------------------------------------------------- contagem
class CountdownRing(QWidget):
    """Anel que esvazia suavemente durante a contagem regressiva."""

    def __init__(self, parent=None, size: int = 128):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._total = 1.0
        self._end = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self.update)

    def start(self, seconds: int) -> None:
        self._total = max(1, seconds)
        self._end = time.monotonic() + seconds
        self._timer.start()
        self.update()

    def stop(self) -> None:
        self._timer.stop()

    def paintEvent(self, _event) -> None:
        p = theme.current()
        remaining = max(0.0, self._end - time.monotonic())
        frac = remaining / self._total
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        stroke = 8
        rect = QRectF(stroke, stroke, self.width() - 2 * stroke, self.height() - 2 * stroke)
        pen = QPen(QColor(p.surface3), stroke)
        painter.setPen(pen)
        painter.drawEllipse(rect)
        pen = QPen(QColor(p.accent), stroke, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 90 * 16, int(frac * 360 * 16))
        font = QFont(self.font())
        font.setPointSizeF(30)
        font.setWeight(QFont.Bold)
        painter.setFont(font)
        painter.setPen(QColor(p.text))
        painter.drawText(self.rect(), Qt.AlignCenter, str(max(1, math.ceil(remaining))) if remaining > 0 else "0")


# --------------------------------------------------------------------------- toast
class Toast(QFrame):
    """Notificação flutuante que aparece e some sozinha."""

    def __init__(self, parent: QWidget, anchor: Optional[QWidget] = None):
        super().__init__(parent)
        self._anchor = anchor
        self.setObjectName("toast")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 10, 16, 10)
        lay.setSpacing(10)
        self.icon = QLabel()
        self.icon.setFixedSize(18, 18)
        self.text = QLabel()
        lay.addWidget(self.icon)
        lay.addWidget(self.text)
        self._opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity)
        self._anim = QPropertyAnimation(self._opacity, b"opacity", self)
        self._anim.setDuration(180)
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._fade_out)
        self.hide()

    def show_message(self, text: str, kind: str = "info", duration_ms: int = 3200) -> None:
        p = theme.current()
        color = {"success": p.success, "warning": p.warning, "danger": p.danger}.get(kind, p.accent2)
        name = {"success": "check", "warning": "alert", "danger": "alert"}.get(kind, "info")
        if p.is_dark:  # toast claro no tema escuro: usa as cores "fortes" do tema claro
            color = {"success": theme.LIGHT.success, "warning": theme.LIGHT.warning,
                     "danger": theme.LIGHT.danger}.get(kind, theme.LIGHT.accent)
        self.icon.setPixmap(icons.pixmap(name, color, 18))
        self.text.setText(text)
        self.adjustSize()
        self._reposition()
        self.show()
        self.raise_()
        self._anim.stop()
        self._anim.setStartValue(self._opacity.opacity() if self.isVisible() else 0.0)
        self._anim.setEndValue(1.0)
        self._anim.start()
        self._hide_timer.start(duration_ms)

    def _reposition(self) -> None:
        parent = self.parentWidget()
        if self._anchor is not None:  # centralizado, um pouco acima da base do alvo
            top_left = self._anchor.mapTo(parent, QPoint(0, 0))
            x = top_left.x() + (self._anchor.width() - self.width()) // 2
            y = top_left.y() + self._anchor.height() - self.height() - 64
        else:
            x = (parent.width() - self.width()) // 2
            y = parent.height() - self.height() - 24
        self.move(QPoint(x, y))

    def _fade_out(self) -> None:
        self._anim.stop()
        self._anim.setStartValue(1.0)
        self._anim.setEndValue(0.0)
        self._anim.start()
        QTimer.singleShot(self._anim.duration(), self.hide)


class LogoLabel(QLabel):
    def __init__(self, size: int, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setPixmap(icons.logo_pixmap(size))


class IconBubble(QFrame):
    """Ícone dentro de um círculo suave (estados vazios e de conclusão)."""

    def __init__(self, name: str, role: str = "accent", size: int = 64, object_name: str = "iconBubble"):
        super().__init__()
        self.setObjectName(object_name)
        self.setFixedSize(size, size)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self._icon = QLabel()
        self._icon.setAlignment(Qt.AlignCenter)
        lay.addWidget(self._icon)
        self._name, self._role, self._size = name, role, size
        self.refresh()

    def refresh(self) -> None:
        color = getattr(theme.current(), self._role)
        self._icon.setPixmap(icons.pixmap(self._name, color, int(self._size * 0.44)))
