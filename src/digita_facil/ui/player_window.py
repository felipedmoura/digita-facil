"""Player flutuante exibido durante a digitação.

Janela sem moldura, sempre no topo e que não recebe foco: os cliques nos
botões não tiram o cursor da janela onde o texto está sendo digitado.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import QPoint, QSize, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QPlainTextEdit, QProgressBar, QStackedWidget, QTextEdit, QVBoxLayout,
    QWidget,
)

from .. import APP_NAME
from ..engine import AstralIndex, format_duration
from . import icons, theme
from .editor_window import fmt_int
from .phase import Phase
from .settings_store import SPEED_OPTIONS, SettingsStore
from .widgets import (
    Banner, CountdownRing, IconBubble, LogoLabel, SegmentedControl, StatusChip, add_shadow,
    button, icon_button, label,
)

SHADOW_MARGIN = 18


class DragArea(QWidget):
    """Área que move a janela sem moldura."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._offset: Optional[QPoint] = None
        self.setCursor(Qt.SizeAllCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._offset = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._offset is not None and event.buttons() & Qt.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._offset)

    def mouseReleaseEvent(self, _event):
        self._offset = None


class PreviewText(QPlainTextEdit):
    clicked = Signal(int)

    def __init__(self):
        super().__init__()
        self.setObjectName("preview")
        self.setReadOnly(True)
        self.setTextInteractionFlags(Qt.NoTextInteraction)
        self.setFocusPolicy(Qt.NoFocus)
        self.document().setDocumentMargin(12)
        self.setFrameShape(QFrame.NoFrame)

    def mousePressEvent(self, event):
        self.clicked.emit(self.cursorForPosition(event.position().toPoint()).position())


class PlayerWindow(QWidget):
    main_clicked = Signal()
    side_clicked = Signal()
    seek_requested = Signal(int)

    WIDTH = 460

    def __init__(self, store: SettingsStore):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.WindowDoesNotAcceptFocus)
        self.store = store
        self.setWindowTitle(APP_NAME)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self._phase: Optional[Phase] = None
        self._index = AstralIndex("")
        self._total = 0
        self._drawn = -1
        self._compact = False

        outer = QVBoxLayout(self)
        outer.setContentsMargins(SHADOW_MARGIN, SHADOW_MARGIN - 6, SHADOW_MARGIN, SHADOW_MARGIN + 6)
        self.card = QFrame(objectName="playerCard")
        add_shadow(self.card, blur=36, dy=8, strength=1.3)
        outer.addWidget(self.card)

        lay = QVBoxLayout(self.card)
        lay.setContentsMargins(20, 14, 16, 20)
        lay.setSpacing(12)

        # --- cabeçalho (arrastável)
        header = DragArea()
        hrow = QHBoxLayout(header)
        hrow.setContentsMargins(0, 0, 0, 0)
        hrow.setSpacing(8)
        hrow.addWidget(LogoLabel(22))
        hrow.addWidget(label(APP_NAME, "rowtitle"))
        hrow.addStretch(1)
        self.chip = StatusChip()
        hrow.addWidget(self.chip)
        self.compact_btn = icon_button("chevron_up", "Modo compacto", 16)
        self.compact_btn.setFocusPolicy(Qt.NoFocus)
        self.compact_btn.clicked.connect(self.toggle_compact)
        hrow.addWidget(self.compact_btn)
        lay.addWidget(header)

        # --- números
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.percent = label("0%", name="percent")
        stats.addWidget(self.percent, 0, Qt.AlignBottom)
        stats.addStretch(1)
        right = QVBoxLayout()
        right.setSpacing(2)
        self.count_lbl = label("", "secondary")
        self.count_lbl.setAlignment(Qt.AlignRight)
        self.time_lbl = label("", "muted")
        self.time_lbl.setAlignment(Qt.AlignRight)
        right.addWidget(self.count_lbl)
        right.addWidget(self.time_lbl)
        stats.addLayout(right)
        lay.addLayout(stats)

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        lay.addWidget(self.progress)

        # --- área central: prévia / contagem / concluído
        self.stack = QStackedWidget()
        self.stack.setMinimumHeight(190)
        self.preview_box = QFrame(objectName="previewBox")
        pb = QVBoxLayout(self.preview_box)
        pb.setContentsMargins(1, 1, 1, 1)
        self.preview = PreviewText()
        self.preview.clicked.connect(self._on_preview_click)
        pb.addWidget(self.preview)
        self.stack.addWidget(self.preview_box)

        countdown = QWidget()
        cl = QVBoxLayout(countdown)
        cl.setSpacing(6)
        cl.addStretch(1)
        self.ring = CountdownRing(size=120)
        cl.addWidget(self.ring, 0, Qt.AlignHCenter)
        cl.addSpacing(8)
        self.cd_title = label("", "section")
        self.cd_title.setAlignment(Qt.AlignCenter)
        self.cd_sub = label("", "muted", wrap=True)
        self.cd_sub.setAlignment(Qt.AlignCenter)
        cl.addWidget(self.cd_title)
        cl.addWidget(self.cd_sub)
        cl.addStretch(1)
        self.stack.addWidget(countdown)

        done = QWidget()
        dl = QVBoxLayout(done)
        dl.setSpacing(6)
        dl.addStretch(1)
        self.done_bubble = IconBubble("check", "success", 72, "doneBubble")
        dl.addWidget(self.done_bubble, 0, Qt.AlignHCenter)
        dl.addSpacing(10)
        t = label("Texto digitado!", "section")
        t.setAlignment(Qt.AlignCenter)
        self.done_sub = label("", "muted", wrap=True)
        self.done_sub.setAlignment(Qt.AlignCenter)
        dl.addWidget(t)
        dl.addWidget(self.done_sub)
        dl.addStretch(1)
        self.stack.addWidget(done)
        lay.addWidget(self.stack, 1)

        self.banner = Banner()
        lay.addWidget(self.banner)

        # --- velocidade
        self.speed_row = QWidget()
        srow = QHBoxLayout(self.speed_row)
        srow.setContentsMargins(0, 0, 0, 0)
        srow.setSpacing(12)
        srow.addWidget(label("Velocidade", "muted"))
        self.speed = SegmentedControl(SPEED_OPTIONS, compact=True)
        self.speed.changed.connect(store.set_preset)
        srow.addWidget(self.speed, 1)
        lay.addWidget(self.speed_row)

        # --- botões
        brow = QHBoxLayout()
        brow.setSpacing(10)
        self.main_btn = button("", "primary", "lg")
        self.side_btn = button("", "danger", "lg")
        for b in (self.main_btn, self.side_btn):
            b.setFocusPolicy(Qt.NoFocus)
            b.setIconSize(QSize(16, 16))
        self.main_btn.clicked.connect(self.main_clicked.emit)
        self.side_btn.clicked.connect(self.side_clicked.emit)
        brow.addWidget(self.main_btn, 3)
        brow.addWidget(self.side_btn, 2)
        lay.addLayout(brow)
        self.keys_hint = label("F8 pausa e continua  ·  F9 cancela  ·  arraste pelo topo para mover", "muted")
        self.keys_hint.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.keys_hint)

        store.changed.connect(lambda: self.speed.set_value(store.cfg.speed_preset))
        self.speed.set_value(store.cfg.speed_preset)
        self.setFixedWidth(self.WIDTH + 2 * SHADOW_MARGIN)

    # ------------------------------------------------------------------ dados
    def load(self, text: str) -> None:
        self._index = AstralIndex(text)
        self._total = len(text)
        self._drawn = -1
        self.preview.setPlainText(text)
        self.preview.setExtraSelections([])
        self.progress.setRange(0, max(self._total, 1))
        self.progress.setValue(0)
        theme.set_prop(self.progress, "state", "")

    def apply_theme(self) -> None:
        self._drawn = -1
        self.done_bubble.refresh()
        from .widgets import refresh_shadows
        refresh_shadows(self)
        if self._phase is not None:
            self.set_phase(self._phase)

    # ------------------------------------------------------------------ fases
    def set_phase(self, phase: Phase, message: Optional[str] = None, warn: bool = False) -> None:
        self._phase = phase
        p = theme.current()
        self.banner.hide()
        if phase is not Phase.COUNTDOWN:
            self.ring.stop()
        if phase is Phase.COUNTDOWN:
            self.chip.set_state("Preparando", p.accent, p.accent_soft)
            self.stack.setCurrentIndex(1)
            self._set_buttons("Pausar", "pause", "primary", "Cancelar", "stop", "danger")
        elif phase is Phase.TYPING:
            self.chip.set_state("Digitando", p.success, p.success_soft)
            self.stack.setCurrentIndex(0)
            self._set_buttons("Pausar", "pause", "primary", "Cancelar", "stop", "danger")
        elif phase is Phase.PAUSED:
            self.chip.set_state("Pausado", p.warning, p.warning_soft)
            self.stack.setCurrentIndex(0)
            self._set_buttons("Continuar", "play", "primary", "Cancelar", "stop", "danger")
            self.banner.show_message(
                message or "Clique em qualquer ponto do texto para escolher de onde continuar.",
                "warning" if warn else "info")
        elif phase is Phase.DONE:
            self.chip.set_state("Concluído", p.success, p.success_soft)
            self.stack.setCurrentIndex(2)
            self._set_buttons("Digitar de novo", "restart", "primary", "Voltar ao editor", "back", "")
            theme.set_prop(self.progress, "state", "done")
        self.preview.viewport().setCursor(Qt.PointingHandCursor if phase is Phase.PAUSED else Qt.ArrowCursor)
        if self._compact:
            self.banner.hide()
        self._fit()

    def _set_buttons(self, main_text, main_icon, main_variant, side_text, side_icon, side_variant):
        self.main_btn.setText(f"  {main_text}")
        theme.set_prop(self.main_btn, "variant", main_variant)
        icons.bind(self.main_btn, main_icon, "accent_text", 16)
        self.side_btn.setText(f"  {side_text}")
        theme.set_prop(self.side_btn, "variant", side_variant)
        icons.bind(self.side_btn, side_icon, "danger" if side_variant == "danger" else "text2", 16)

    def show_countdown(self, seconds: int, resuming: bool) -> None:
        if resuming:
            self.cd_title.setText("Continuando…")
            self.cd_sub.setText("Deixe o cursor onde a digitação deve seguir.")
        else:
            self.cd_title.setText("Clique onde o texto deve ser digitado")
            self.cd_sub.setText("Esta janela não rouba o foco: use os botões à vontade.")
        self.ring.start(seconds)
        if self._compact:
            self.toggle_compact()

    def set_done_summary(self, chars: int, elapsed: float) -> None:
        self.done_sub.setText(f"{fmt_int(chars)} caracteres em {format_duration(elapsed)}.")

    def update_progress(self, pos: int, elapsed: float, remaining: float) -> None:
        total = self._total
        pos = min(pos, total)
        if pos != self._drawn:
            self._drawn = pos
            self._paint_preview(pos)
        self.progress.setValue(pos)
        self.percent.setText(f"{pos * 100 // max(total, 1)}%")
        self.count_lbl.setText(f"{fmt_int(pos)} de {fmt_int(total)} caracteres")
        if pos >= total or self._phase is Phase.DONE:
            self.time_lbl.setText(f"Tempo total {format_duration(elapsed)}")
        else:
            self.time_lbl.setText(f"{format_duration(elapsed)} decorrido  ·  ≈ {format_duration(remaining)} restante")

    def _paint_preview(self, pos: int) -> None:
        p = theme.current()
        doc_pos = self._index.to_tk(pos)
        done = QTextEdit.ExtraSelection()
        c = QTextCursor(self.preview.document())
        c.setPosition(0)
        c.setPosition(doc_pos, QTextCursor.KeepAnchor)
        done.cursor = c
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(p.done_fg))
        done.format = fmt
        selections = [done]
        if pos < self._total:
            cur = QTextEdit.ExtraSelection()
            c2 = QTextCursor(self.preview.document())
            c2.setPosition(doc_pos)
            c2.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor)
            cur.cursor = c2
            f2 = QTextCharFormat()
            f2.setBackground(QColor(p.cursor))
            f2.setForeground(QColor(p.cursor_text))
            cur.format = f2
            selections.append(cur)
        self.preview.setExtraSelections(selections)
        view = QTextCursor(self.preview.document())
        view.setPosition(doc_pos)
        self.preview.setTextCursor(view)
        self.preview.centerCursor()

    # ------------------------------------------------------------------ janela
    def toggle_compact(self) -> None:
        self._compact = not self._compact
        for w in (self.stack, self.speed_row, self.keys_hint):
            w.setVisible(not self._compact)
        if self._compact:
            self.banner.hide()
        elif self._phase is not None:
            self.set_phase(self._phase)
        icons.bind(self.compact_btn, "chevron_down" if self._compact else "chevron_up", "text2", 16)
        self.compact_btn.setToolTip("Expandir" if self._compact else "Modo compacto")
        self._fit()

    def _fit(self) -> None:
        """Ajusta a altura ao conteúdo, mantendo a base da janela no lugar."""
        bottom = self.geometry().bottom()
        self.card.layout().activate()
        self.layout().activate()
        height = self.sizeHint().height()
        if height == self.height():
            return
        self.resize(self.width(), height)
        if self.isVisible():
            self.move(self.x(), bottom - height + 1)

    def place_default(self) -> None:
        """Canto inferior direito da área útil da tela principal."""
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        self.move(area.right() - self.width() + 1, area.bottom() - self.height() + 1)

    def _on_preview_click(self, doc_pos: int) -> None:
        if self._phase is Phase.PAUSED:
            self.seek_requested.emit(self._index.from_tk(doc_pos))
