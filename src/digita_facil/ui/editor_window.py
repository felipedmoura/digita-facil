"""Janela principal: onde o texto é colado e a digitação é iniciada."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut, QTextOption
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QGridLayout, QHBoxLayout, QMainWindow, QPlainTextEdit,
    QVBoxLayout, QWidget,
)

from .. import APP_NAME
from ..engine import estimate_seconds, format_duration, normalize_text
from . import theme
from .settings_store import SPEED_OPTIONS, SettingsStore
from .widgets import (
    Card, IconBubble, LogoLabel, SegmentedControl, Toast, button, divider, icon_button, label,
    make_menu, shortcut_hint,
)

FILE_FILTER = ("Textos e código (*.txt *.md *.csv *.json *.xml *.html *.css *.js *.ts *.py "
               "*.java *.cs *.sql *.yml *.yaml);;Todos os arquivos (*.*)")


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def read_text_file(path: str) -> str:
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return normalize_text(raw.decode(enc))
        except UnicodeDecodeError:
            continue
    return ""


class TextEditor(QPlainTextEdit):
    """Editor que também aceita arquivos arrastados."""

    file_dropped = Signal(str)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        urls = [u for u in event.mimeData().urls() if u.isLocalFile()]
        if urls:
            self.file_dropped.emit(urls[0].toLocalFile())
            event.acceptProposedAction()
        else:
            super().dropEvent(event)


class EditorWindow(QMainWindow):
    start_requested = Signal()
    settings_requested = Signal()
    theme_toggle_requested = Signal()
    closing = Signal()

    def __init__(self, store: SettingsStore):
        super().__init__()
        self.store = store
        self.cfg = store.cfg
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(640, 600)
        self.resize(920, 760)

        page = QWidget(objectName="page")
        self.setCentralWidget(page)
        root = QVBoxLayout(page)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(16)

        root.addLayout(self._build_header())
        self.editor_card = self._build_editor_card()
        root.addWidget(self.editor_card, 1)
        root.addWidget(self._build_speed_card())
        root.addLayout(self._build_footer())

        self.toast = Toast(page, anchor=self.editor_card)
        QShortcut(QKeySequence("Ctrl+Return"), self, activated=self.start_requested.emit)
        QShortcut(QKeySequence("Ctrl+O"), self, activated=self.open_file)
        QShortcut(QKeySequence("Ctrl+,"), self, activated=self.settings_requested.emit)

        store.changed.connect(self.refresh)
        self.text.textChanged.connect(self.refresh)
        self.refresh()

    # ------------------------------------------------------------------ layout
    def _build_header(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(12)
        row.addWidget(LogoLabel(40))
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(label(APP_NAME, name="title"))
        titles.addWidget(label("Cole um texto e deixe que ele seja digitado para você.", "muted"))
        row.addLayout(titles)
        row.addStretch(1)
        self.theme_btn = icon_button("moon", "Alternar tema claro/escuro")
        self.theme_btn.clicked.connect(self.theme_toggle_requested.emit)
        settings_btn = icon_button("settings", "Configurações (Ctrl+,)")
        settings_btn.clicked.connect(self.settings_requested.emit)
        row.addWidget(self.theme_btn)
        row.addWidget(settings_btn)
        return row

    def _build_editor_card(self) -> Card:
        card = Card()
        lay = QVBoxLayout(card)
        lay.setContentsMargins(1, 1, 1, 1)
        lay.setSpacing(0)

        area = QWidget()
        grid = QGridLayout(area)
        grid.setContentsMargins(0, 0, 0, 0)
        self.text = TextEditor()
        self.text.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.text.document().setDocumentMargin(18)
        self.text.file_dropped.connect(self.load_file)
        grid.addWidget(self.text, 0, 0)
        self.empty = self._build_empty_state()
        grid.addWidget(self.empty, 0, 0, Qt.AlignCenter)
        lay.addWidget(area, 1)

        lay.addWidget(divider())
        bar = QHBoxLayout()
        bar.setContentsMargins(10, 8, 16, 8)
        bar.setSpacing(2)
        for text, name, slot, tip in (
            ("Colar", "clipboard", self.paste, "Substitui o texto pelo que está copiado (Ctrl+Z desfaz)"),
            ("Abrir", "folder", self.open_file, "Abrir arquivo de texto (Ctrl+O) — ou arraste para cá"),
            ("Recentes", "history", self.show_history, "Textos digitados recentemente"),
            ("Limpar", "trash", self.clear, "Apagar o texto (Ctrl+Z desfaz)"),
        ):
            b = button(f" {text}", "ghost", icon=name)
            b.setToolTip(tip)
            b.clicked.connect(slot)
            bar.addWidget(b)
            if name == "history":
                self.history_btn = b
        bar.addStretch(1)
        self.stats = label("", "muted")
        bar.addWidget(self.stats)
        lay.addLayout(bar)
        return card

    def _build_empty_state(self) -> QWidget:
        w = QWidget()
        w.setAttribute(Qt.WA_TranslucentBackground)
        lay = QVBoxLayout(w)
        lay.setSpacing(6)
        self.empty_bubble = IconBubble("clipboard")
        lay.addWidget(self.empty_bubble, 0, Qt.AlignHCenter)
        lay.addSpacing(10)
        title = label("Cole o texto que deve ser digitado", "section")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)
        sub = label("Use Ctrl+V, arraste um arquivo para cá ou comece a escrever.", "muted")
        sub.setAlignment(Qt.AlignCenter)
        lay.addWidget(sub)
        lay.addSpacing(14)
        row = QHBoxLayout()
        row.setSpacing(10)
        paste = button(" Colar texto", "primary", icon="clipboard")
        paste.clicked.connect(self.paste)
        open_btn = button(" Abrir arquivo", icon="folder")
        open_btn.clicked.connect(self.open_file)
        row.addStretch(1)
        row.addWidget(paste)
        row.addWidget(open_btn)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addSpacing(18)
        tip = QHBoxLayout()
        tip.addStretch(1)
        tip.addWidget(label("Dica: em qualquer programa, copie um texto e aperte", "muted"))
        tip.addWidget(shortcut_hint("F7", ""))
        tip.addStretch(1)
        lay.addLayout(tip)
        return w

    def _build_speed_card(self) -> Card:
        card = Card()
        lay = QHBoxLayout(card)
        lay.setContentsMargins(20, 14, 14, 14)
        lay.setSpacing(16)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(label("Velocidade", "section"))
        self.speed_desc = label("", "muted")
        col.addWidget(self.speed_desc)
        lay.addLayout(col)
        lay.addStretch(1)
        self.speed = SegmentedControl(SPEED_OPTIONS)
        self.speed.setMinimumWidth(380)
        self.speed.changed.connect(self.store.set_preset)
        lay.addWidget(self.speed)
        return card

    def _build_footer(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(18)
        row.addWidget(shortcut_hint("F7", "Digitar o que está copiado"))
        row.addWidget(shortcut_hint("F8", "Iniciar / pausar"))
        row.addWidget(shortcut_hint("F9", "Cancelar"))
        row.addStretch(1)
        self.start_btn = button("  Iniciar digitação", "primary", "lg", icon="play")
        self.start_btn.setIconSize(QSize(16, 16))
        self.start_btn.setToolTip("Ctrl+Enter ou F8")
        self.start_btn.clicked.connect(self.start_requested.emit)
        row.addWidget(self.start_btn)
        return row

    # ------------------------------------------------------------------ API
    def get_text(self) -> str:
        return self.text.toPlainText()

    def set_text(self, value: str) -> None:
        cursor = self.text.textCursor()
        cursor.beginEditBlock()
        cursor.select(cursor.SelectionType.Document)
        cursor.insertText(value)
        cursor.endEditBlock()
        cursor.movePosition(cursor.MoveOperation.Start)
        self.text.setTextCursor(cursor)

    def notify(self, message: str, kind: str = "info", duration_ms: int = 3200) -> None:
        self.toast.show_message(message, kind, duration_ms)

    def apply_theme(self) -> None:
        from . import icons
        icons.bind(self.theme_btn, "sun" if theme.current().is_dark else "moon", "text2")
        self.empty_bubble.refresh()

    # ------------------------------------------------------------------ ações
    def paste(self) -> None:
        data = QApplication.clipboard().text()
        if not data:
            self.notify("A área de transferência não contém texto.", "warning")
            return
        self.set_text(normalize_text(data))
        self.text.setFocus()
        self.notify("Texto colado — Ctrl+Z desfaz", "success")

    def open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Abrir arquivo de texto", "", FILE_FILTER)
        if path:
            self.load_file(path)

    def load_file(self, path: str) -> None:
        try:
            data = read_text_file(path)
        except OSError as exc:
            self.notify(f"Não foi possível abrir: {exc.strerror}", "danger")
            return
        self.set_text(data)
        self.notify(f"{Path(path).name} carregado", "success")

    def clear(self) -> None:
        if self.get_text():
            self.set_text("")
            self.notify("Texto apagado — Ctrl+Z desfaz")
        self.text.setFocus()

    def show_history(self) -> None:
        menu = make_menu(self)
        history = self.cfg.history
        if not history:
            menu.addAction("Nenhum texto digitado ainda").setEnabled(False)
        for text in history:
            preview = " ".join(text.split())
            if len(preview) > 64:
                preview = preview[:61].rstrip() + "…"
            action = menu.addAction(f"{preview}    ·  {fmt_int(len(text))} car.")
            action.triggered.connect(lambda _=False, t=text: self._use_history(t))
        if history:
            menu.addSeparator()
            menu.addAction("Limpar histórico").triggered.connect(self._clear_history)
        menu.exec(self.history_btn.mapToGlobal(self.history_btn.rect().bottomLeft()))

    def _use_history(self, text: str) -> None:
        self.set_text(text)
        self.notify("Texto do histórico carregado — Ctrl+Z desfaz", "success")

    def _clear_history(self) -> None:
        self.cfg.history.clear()
        self.notify("Histórico apagado")

    # ------------------------------------------------------------------ estado
    def refresh(self) -> None:
        text = self.get_text()
        self.empty.setVisible(not text)
        if text:
            words = len(text.split())
            eta = estimate_seconds(len(text), self.store.typing)
            self.stats.setText(f"{fmt_int(len(text))} caracteres  ·  {fmt_int(words)} palavras"
                               f"  ·  ≈ {format_duration(eta)}")
        else:
            self.stats.setText("Nenhum texto")
        self.start_btn.setEnabled(bool(text.strip()))
        self.speed.set_value(self.cfg.speed_preset)
        self.speed_desc.setText(self.store.speed_description())

    def closeEvent(self, event) -> None:
        self.closing.emit()
        event.accept()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.toast.isVisible():
            QTimer.singleShot(0, self.toast._reposition)
