"""Paletas clara/escura e folha de estilos (QSS) do aplicativo."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from string import Template

from PySide6.QtGui import QColor, QFont, QFontDatabase
from PySide6.QtWidgets import QApplication, QWidget


@dataclass(frozen=True)
class Palette:
    name: str
    bg: str
    surface: str
    surface2: str
    surface3: str
    border: str
    border_strong: str
    text: str
    text2: str
    muted: str
    accent: str
    accent2: str
    accent_hover: str
    accent_pressed: str
    accent_soft: str
    accent_text: str
    success: str
    success_soft: str
    warning: str
    warning_soft: str
    danger: str
    danger_soft: str
    cursor: str
    cursor_text: str
    done_fg: str
    done_bg: str
    segment_checked: str
    toast_bg: str
    toast_text: str
    shadow_alpha: int

    @property
    def is_dark(self) -> bool:
        return self.name == "dark"

    def shadow(self) -> QColor:
        return QColor(0, 0, 0, self.shadow_alpha) if self.is_dark else QColor(15, 23, 42, self.shadow_alpha)


LIGHT = Palette(
    name="light",
    bg="#F5F6FA", surface="#FFFFFF", surface2="#F3F4F8", surface3="#E9EBF2",
    border="#E6E8EF", border_strong="#D6DAE4",
    text="#0F172A", text2="#475569", muted="#8B93A7",
    accent="#4F46E5", accent2="#7C5CFF", accent_hover="#4338CA", accent_pressed="#3730A3",
    accent_soft="#EEF0FF", accent_text="#FFFFFF",
    success="#15803D", success_soft="#E7F6EC",
    warning="#B45309", warning_soft="#FEF3E2",
    danger="#DC2626", danger_soft="#FDECEC",
    cursor="#5EEAD4", cursor_text="#0F172A",
    done_fg="#64748B", done_bg="#EEF0FF",
    segment_checked="#FFFFFF", toast_bg="#0F172A", toast_text="#F8FAFC",
    shadow_alpha=26,
)

DARK = Palette(
    name="dark",
    bg="#0D0F14", surface="#151821", surface2="#1B1F2A", surface3="#262B38",
    border="#232836", border_strong="#323848",
    text="#E8EAF0", text2="#A9B1C4", muted="#6F7890",
    accent="#6D63FF", accent2="#9B7BFF", accent_hover="#7F76FF", accent_pressed="#5B50F0",
    accent_soft="#23214A", accent_text="#FFFFFF",
    success="#34D399", success_soft="#0F2A20",
    warning="#FBBF24", warning_soft="#2D2310",
    danger="#F87171", danger_soft="#341A1C",
    cursor="#2DD4BF", cursor_text="#0D0F14",
    done_fg="#7B84A0", done_bg="#1E1D3E",
    segment_checked="#2A3042", toast_bg="#E8EAF0", toast_text="#0D0F14",
    shadow_alpha=110,
)

_current: Palette = LIGHT


def current() -> Palette:
    return _current


QSS = Template(r"""
QWidget { color: $text; }
QMainWindow, QDialog, QWidget#page { background: $bg; }
QToolTip {
    background: $surface; color: $text; border: 1px solid $border_strong;
    border-radius: 8px; padding: 6px 10px;
}

/* Tipografia */
QLabel#title { font-size: 16pt; font-weight: 600; }
QLabel#percent { font-size: 26pt; font-weight: 700; }
QLabel[role="muted"] { color: $muted; font-size: 9pt; }
QLabel[role="secondary"] { color: $text2; }
QLabel[role="section"] { font-size: 10.5pt; font-weight: 600; }
QLabel[role="overline"] { color: $muted; font-size: 8.5pt; font-weight: 600; letter-spacing: 1px; }
QLabel[role="rowtitle"] { font-weight: 600; }
QLabel[role="kbd"] {
    background: $surface; color: $text2; border: 1px solid $border_strong;
    border-bottom-width: 2px; border-radius: 6px; padding: 1px 7px;
    font-size: 8.5pt; font-weight: 600;
}

/* Superfícies */
QFrame#card { background: $surface; border: 1px solid $border; border-radius: 16px; }
QFrame#playerCard { background: $surface; border: 1px solid $border; border-radius: 22px; }
QFrame#previewBox { background: $surface2; border: 1px solid $border; border-radius: 14px; }
QFrame#divider { background: $border; border: none; min-height: 1px; max-height: 1px; }
QFrame#iconBubble { background: $accent_soft; border-radius: 32px; }
QFrame#doneBubble { background: $success_soft; border-radius: 36px; }

/* Botões */
QPushButton {
    background: $surface; border: 1px solid $border_strong; border-radius: 10px;
    padding: 8px 16px; font-weight: 600; color: $text;
}
QPushButton:hover { background: $surface2; }
QPushButton:pressed { background: $surface3; }
QPushButton:disabled { color: $muted; background: $surface2; border-color: $border; }
QPushButton[variant="primary"] { background: $accent; border-color: $accent; color: $accent_text; }
QPushButton[variant="primary"]:hover { background: $accent_hover; border-color: $accent_hover; }
QPushButton[variant="primary"]:pressed { background: $accent_pressed; border-color: $accent_pressed; }
QPushButton[variant="primary"]:disabled { background: $surface3; border-color: $surface3; color: $muted; }
QPushButton[variant="danger"] { color: $danger; }
QPushButton[variant="danger"]:hover { background: $danger_soft; border-color: $danger; }
QPushButton[variant="ghost"] {
    background: transparent; border: 1px solid transparent; color: $text2;
    padding: 6px 10px; font-weight: 500;
}
QPushButton[variant="ghost"]:hover { background: $surface2; color: $text; }
QPushButton[variant="ghost"]:pressed { background: $surface3; }
QPushButton[size="lg"] { padding: 11px 22px; font-size: 10.5pt; border-radius: 12px; }
QToolButton[variant="icon"] { background: transparent; border: none; border-radius: 10px; padding: 7px; }
QToolButton[variant="icon"]:hover { background: $surface3; }
QToolButton[variant="icon"]:pressed { background: $border_strong; }

/* Controle segmentado */
QFrame#segmented { background: $surface2; border: 1px solid $border; border-radius: 11px; }
QFrame#segmented QPushButton {
    background: transparent; border: 1px solid transparent; border-radius: 8px;
    padding: 6px 14px; color: $text2; font-weight: 500;
}
QFrame#segmented QPushButton:hover { color: $text; }
QFrame#segmented QPushButton:checked {
    background: $segment_checked; border: 1px solid $border_strong; color: $text; font-weight: 600;
}

/* Campos */
QPlainTextEdit {
    background: transparent; border: none; font-size: 11pt;
    selection-background-color: $accent_soft; selection-color: $text;
}
QPlainTextEdit#preview { font-size: 10.5pt; }
QSpinBox {
    background: $surface; border: 1px solid $border_strong; border-radius: 8px;
    padding: 6px 10px; min-width: 64px; selection-background-color: $accent_soft;
    selection-color: $text;
}
QSpinBox:focus { border-color: $accent; }

/* Progresso */
QProgressBar { background: $surface3; border: none; border-radius: 4px; min-height: 8px; max-height: 8px; }
QProgressBar::chunk {
    border-radius: 4px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 $accent2, stop:1 $accent);
}
QProgressBar[state="done"]::chunk { background: $success; }

/* Rolagem */
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget#page { background: $bg; }
QScrollBar:vertical { background: transparent; width: 12px; margin: 6px 3px 6px 3px; }
QScrollBar::handle:vertical { background: $border_strong; border-radius: 3px; min-height: 32px; }
QScrollBar::handle:vertical:hover { background: $muted; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

/* Menus */
QMenu { background: $surface; border: 1px solid $border_strong; border-radius: 12px; padding: 6px; }
QMenu::item { padding: 8px 18px 8px 12px; border-radius: 8px; color: $text; }
QMenu::item:selected { background: $surface2; }
QMenu::item:disabled { color: $muted; }
QMenu::separator { height: 1px; background: $border; margin: 6px 8px; }

/* Avisos */
QFrame#toast { background: $toast_bg; border-radius: 12px; }
QFrame#toast QLabel { color: $toast_text; font-weight: 500; }
""")


def _pick_font() -> QFont:
    families = set(QFontDatabase.families())
    for name in ("Segoe UI Variable Text", "Segoe UI", "Inter", "Helvetica Neue", "Arial"):
        if name in families:
            font = QFont(name, 10)
            font.setHintingPreference(QFont.PreferNoHinting)
            return font
    return QFont()


def apply(app: QApplication, palette: Palette) -> None:
    global _current
    _current = palette
    app.setFont(_pick_font())
    app.setStyle("Fusion")
    app.setStyleSheet(QSS.substitute(asdict(palette)))
    from . import icons  # evita import circular
    icons.refresh()
    for w in app.allWidgets():
        w.update()


def set_prop(widget: QWidget, name: str, value) -> None:
    """Altera uma propriedade usada no QSS e reaplica o estilo do widget."""
    widget.setProperty(name, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()
