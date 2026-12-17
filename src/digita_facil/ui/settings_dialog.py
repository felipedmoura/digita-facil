"""Janela de configurações (as mudanças valem na hora)."""

from __future__ import annotations

from typing import Callable, List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox, QDialog, QHBoxLayout, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from .settings_store import THEME_OPTIONS, SettingsStore
from .widgets import Card, SegmentedControl, ToggleSwitch, button, divider, label


class SettingsDialog(QDialog):
    def __init__(self, store: SettingsStore, parent=None):
        super().__init__(parent)
        self.store = store
        self._syncers: List[Callable[[], None]] = []
        self.setWindowTitle("Configurações")
        self.setModal(True)
        self.resize(600, 700)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        content = QWidget(objectName="page")
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        lay = QVBoxLayout(content)
        lay.setContentsMargins(28, 24, 28, 12)
        lay.setSpacing(8)
        lay.addWidget(label("Configurações", name="title"))
        lay.addWidget(label("As alterações são aplicadas na hora, inclusive durante a digitação.", "muted"))
        lay.addSpacing(10)

        t = store.typing
        self._section(lay, "Digitação", [
            ("Intervalo entre teclas",
             "Tempo base entre um caractere e outro. Os presets de velocidade ajustam este valor.",
             self._spin(0, 2000, 5, " ms", lambda: t.delay_ms, store.set_delay)),
            ("Ritmo humano",
             "Varia o intervalo e faz pausas maiores depois de pontuação, como uma pessoa.",
             self._toggle(lambda: t.humanize, lambda v: store.set_typing("humanize", v))),
            ("Simular erros de digitação",
             "De vez em quando erra uma tecla vizinha e corrige com Backspace.",
             self._toggle(lambda: t.typos, lambda v: store.set_typing("typos", v))),
        ])
        self._section(lay, "Contagem regressiva", [
            ("Antes de começar", "Tempo para clicar onde o texto deve ser digitado.",
             self._spin(0, 60, 1, " s", lambda: store.cfg.countdown,
                        lambda v: store.set_option("countdown", v))),
            ("Ao continuar", "Tempo para reposicionar o cursor depois de uma pausa.",
             self._spin(0, 30, 1, " s", lambda: store.cfg.resume_countdown,
                        lambda v: store.set_option("resume_countdown", v))),
        ])
        self._section(lay, "Destino", [
            ("Shift+Enter nas quebras de linha",
             "Para chats em que Enter envia a mensagem (WhatsApp, Teams, Slack, Discord).",
             self._toggle(lambda: t.shift_enter, lambda v: store.set_typing("shift_enter", v))),
            ("Ignorar indentação",
             "Não digita espaços e tabs do início das linhas — para editores de código que indentam sozinhos.",
             self._toggle(lambda: t.skip_indent, lambda v: store.set_typing("skip_indent", v))),
            ("Modo compatibilidade",
             "Simula teclas físicas. Use se o programa de destino não receber o texto "
             "(acesso remoto, máquinas virtuais, jogos).",
             self._toggle(lambda: t.vk_mode, lambda v: store.set_typing("vk_mode", v))),
        ])
        self._section(lay, "Segurança e avisos", [
            ("Failsafe no canto da tela",
             "Levar o mouse ao canto superior esquerdo da tela pausa a digitação na hora.",
             self._toggle(lambda: t.failsafe, lambda v: store.set_typing("failsafe", v))),
            ("Avisos sonoros", "Toca um som ao concluir e quando a digitação pausar sozinha.",
             self._toggle(lambda: store.cfg.sound, lambda v: store.set_option("sound", v))),
        ])
        theme_ctrl = SegmentedControl(THEME_OPTIONS, compact=True)
        theme_ctrl.changed.connect(lambda v: store.set_option("theme", v))
        self._syncers.append(lambda: theme_ctrl.set_value(store.cfg.theme))
        self._section(lay, "Aparência", [
            ("Tema", "Siga o Windows ou escolha um tema fixo.", theme_ctrl),
        ])
        lay.addStretch(1)

        outer.addWidget(divider())
        footer = QWidget(objectName="page")
        frow = QHBoxLayout(footer)
        frow.setContentsMargins(24, 12, 24, 14)
        reset = button("Restaurar padrões", "ghost", icon="restart")
        reset.clicked.connect(store.reset)
        done = button("Concluir", "primary")
        done.setDefault(True)
        done.clicked.connect(self.accept)
        frow.addWidget(reset)
        frow.addStretch(1)
        frow.addWidget(done)
        outer.addWidget(footer)

        store.changed.connect(self._sync)
        self._sync()

    # ------------------------------------------------------------------ montagem
    def _section(self, lay: QVBoxLayout, title: str, rows) -> None:
        lay.addSpacing(8)
        overline = label(title.upper(), "overline")
        overline.setContentsMargins(4, 0, 0, 4)
        lay.addWidget(overline)
        card = Card(shadow=False)
        col = QVBoxLayout(card)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        for i, (name, desc, control) in enumerate(rows):
            if i:
                col.addWidget(divider())
            row = QHBoxLayout()
            row.setContentsMargins(18, 14, 18, 14)
            row.setSpacing(24)
            texts = QVBoxLayout()
            texts.setSpacing(3)
            texts.addWidget(label(name, "rowtitle"))
            texts.addWidget(label(desc, "muted", wrap=True))
            row.addLayout(texts, 1)
            row.addWidget(control, 0, Qt.AlignVCenter | Qt.AlignRight)
            col.addLayout(row)
        lay.addWidget(card)

    def _toggle(self, getter, setter) -> ToggleSwitch:
        sw = ToggleSwitch(getter())
        sw.toggled.connect(setter)
        self._syncers.append(lambda: sw.set_checked_silently(getter()) if sw.isChecked() != getter() else None)
        return sw

    def _spin(self, lo, hi, step, suffix, getter, setter) -> QSpinBox:
        sp = QSpinBox()
        sp.setRange(lo, hi)
        sp.setSingleStep(step)
        sp.setSuffix(suffix)
        sp.setAlignment(Qt.AlignRight)
        sp.setButtonSymbols(QAbstractSpinBox.NoButtons)
        sp.setFixedWidth(96)
        sp.setValue(getter())
        sp.valueChanged.connect(setter)

        def sync():
            if sp.value() != getter():
                sp.blockSignals(True)
                sp.setValue(getter())
                sp.blockSignals(False)
        self._syncers.append(sync)
        return sp

    def _sync(self) -> None:
        for fn in self._syncers:
            fn()
