"""Ícones vetoriais próprios (SVG) e logo do aplicativo."""

from __future__ import annotations

import weakref
from importlib import resources
from typing import Callable, Dict, Tuple

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QGuiApplication, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from . import theme

_STROKE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           'stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')

_FILL = 'fill="{c}" stroke="none"'

_BODIES: Dict[str, str] = {
    "clipboard": '<rect x="8" y="2.5" width="8" height="4" rx="1.2"/>'
                 '<path d="M16 4.5h1.5A2.5 2.5 0 0 1 20 7v12a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 19V7'
                 'a2.5 2.5 0 0 1 2.5-2.5H8"/><path d="M8.5 12h7M8.5 16h4.5"/>',
    "folder": '<path d="M3.5 7.5A2.5 2.5 0 0 1 6 5h3.2l2 2.2H18a2.5 2.5 0 0 1 2.5 2.5v7.8A2.5 2.5 0 0 1 18 20H6'
              'a2.5 2.5 0 0 1-2.5-2.5z"/>',
    "history": '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3.5 4.5v4h4"/><path d="M12 8v4.2l2.8 1.8"/>',
    "trash": '<path d="M4.5 7h15"/><path d="M9.5 7V5a1.5 1.5 0 0 1 1.5-1.5h2A1.5 1.5 0 0 1 14.5 5v2"/>'
             '<path d="M6.5 7l.9 11.6a2 2 0 0 0 2 1.9h5.2a2 2 0 0 0 2-1.9L17.5 7"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4'
           'M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/>',
    "moon": '<path d="M20 14.2A8.5 8.5 0 1 1 9.8 4a6.8 6.8 0 0 0 10.2 10.2z"/>',
    "settings": '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    "play": f'<path d="M8 5.8v12.4a1.2 1.2 0 0 0 1.8 1l10-6.2a1.2 1.2 0 0 0 0-2L9.8 4.8A1.2 1.2 0 0 0 8 5.8z" {_FILL}/>',
    "pause": f'<rect x="6" y="5" width="4.2" height="14" rx="1.3" {_FILL}/>'
             f'<rect x="13.8" y="5" width="4.2" height="14" rx="1.3" {_FILL}/>',
    "stop": f'<rect x="6" y="6" width="12" height="12" rx="2.5" {_FILL}/>',
    "restart": '<path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><path d="M20.5 4.5v4h-4"/>',
    "back": '<path d="M14.5 18l-6-6 6-6"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "close": '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    "alert": '<path d="M10.3 4.2L2.9 17.5a2 2 0 0 0 1.7 3h14.8a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0z"/>'
             '<path d="M12 9.5v4"/><path d="M12 17h.01"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.8h.01"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "chevron_down": '<path d="M6 9.5l6 6 6-6"/>',
    "chevron_up": '<path d="M6 14.5l6-6 6 6"/>',
    "keyboard": '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/>'
                '<path d="M6.5 10h.01M10 10h.01M13.5 10h.01M17 10h.01M7.5 14h9"/>',
    "upload": '<path d="M12 15V4M7.5 8.5L12 4l4.5 4.5"/><path d="M4 15v3a2.5 2.5 0 0 0 2.5 2.5h11A2.5 2.5 0 0 0 20 18v-3"/>',
}


def _device_ratio() -> float:
    app = QGuiApplication.instance()
    if app is None:
        return 2.0
    return max([s.devicePixelRatio() for s in app.screens()] + [1.0])


def render_svg(data: bytes, size: int) -> QPixmap:
    dpr = _device_ratio()
    px = max(1, round(size * dpr))
    pm = QPixmap(px, px)
    pm.fill(Qt.transparent)
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(QByteArray(data)).render(painter, QRectF(0, 0, px, px))
    painter.end()
    pm.setDevicePixelRatio(dpr)
    return pm


def pixmap(name: str, color: str, size: int = 18) -> QPixmap:
    body = _BODIES[name].replace("{c}", color)
    return render_svg(_STROKE.format(c=color, body=body).encode(), size)


def icon(name: str, color: str, size: int = 18) -> QIcon:
    return QIcon(pixmap(name, color, size))


# --------------------------------------------------------------------------- logo
def logo_svg() -> bytes:
    return resources.files("digita_facil").joinpath("assets/logo.svg").read_bytes()


def logo_pixmap(size: int) -> QPixmap:
    return render_svg(logo_svg(), size)


def app_icon() -> QIcon:
    ic = QIcon()
    data = logo_svg()
    for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
        pm = QPixmap(s, s)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        QSvgRenderer(QByteArray(data)).render(p, QRectF(0, 0, s, s))
        p.end()
        ic.addPixmap(pm)
    return ic


# --------------------------------------------------------------------------- tema
# Widgets com ícone registrado são recoloridos quando o tema muda.
_bound: Dict[int, Tuple[weakref.ref, Callable]] = {}


def bind(widget, name: str, role: str = "text2", size: int = 18) -> None:
    """Define o ícone de ``widget`` com a cor ``role`` da paleta e o mantém em sincronia.

    Chamar de novo para o mesmo widget substitui o ícone anterior.
    """
    ref = weakref.ref(widget)

    def apply():
        target = ref()
        if target is not None:
            target.setIcon(icon(name, getattr(theme.current(), role), size))

    _bound[id(widget)] = (ref, apply)
    apply()


def refresh() -> None:
    for key, (ref, apply) in list(_bound.items()):
        try:
            if ref() is None:
                raise RuntimeError
            apply()
        except RuntimeError:  # widget destruído
            _bound.pop(key, None)
