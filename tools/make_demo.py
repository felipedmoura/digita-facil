"""Gera o GIF de demonstração (docs/demo.gif) e a imagem de divulgação (docs/social-preview.png).

Os quadros são renderizados com a interface real do app (sem gravar a tela):
o editor, o player e uma janela de destino genérica onde o texto "aparece".

Uso: python tools/make_demo.py    (requer Pillow: pip install pillow)
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("DIGITA_FACIL_HOME", tempfile.mkdtemp(prefix="digita-demo-"))

from PIL import Image  # noqa: E402
from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import (  # noqa: E402
    QAbstractTextDocumentLayout, QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath,
    QPalette, QPen, QTextDocument, QTextOption,
)

from digita_facil.app import create_app  # noqa: E402
from digita_facil.ui import icons, theme  # noqa: E402
from digita_facil.ui.phase import Phase  # noqa: E402

W, H = 1000, 620
DOCS = ROOT / "docs"
TEXT = ("Olá, equipe!\n\nSeguem os pontos da reunião de hoje: o relatório será publicado "
        "na sexta-feira, depois da revisão final dos números.\n\nObrigado pela colaboração!")
FONT = "Segoe UI"


# --------------------------------------------------------------------------- desenho
def to_image(widget) -> QImage:
    widget.ensurePolished()
    return widget.grab().toImage()


def rounded(p: QPainter, rect: QRectF, radius: float, fill, pen=None) -> None:
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    p.fillPath(path, fill)
    if pen:
        p.setPen(pen)
        p.drawPath(path)


def background(p: QPainter) -> None:
    g = QLinearGradient(0, 0, W, H)
    g.setColorAt(0, QColor("#EEF0FF"))
    g.setColorAt(1, QColor("#E0F2FE"))
    p.fillRect(0, 0, W, H, g)


def caption(p: QPainter, step: str, text: str) -> None:
    font = QFont(FONT, 12)
    font.setWeight(QFont.DemiBold)
    p.setFont(font)
    full = f"{step}   {text}" if step else text
    width = p.fontMetrics().horizontalAdvance(full) + 56
    rect = QRectF((W - width) / 2, H - 58, width, 40)
    rounded(p, rect, 20, QColor("#0F172A"))
    if step:
        p.setPen(QColor("#5EEAD4"))
        sw = p.fontMetrics().horizontalAdvance(step)
        p.drawText(QRectF(rect.x() + 28, rect.y(), sw + 4, rect.height()), Qt.AlignVCenter, step)
        p.setPen(QColor("#F8FAFC"))
        p.drawText(QRectF(rect.x() + 28 + sw + p.fontMetrics().horizontalAdvance("   "), rect.y(),
                          width, rect.height()), Qt.AlignVCenter, text)
    else:
        p.setPen(QColor("#F8FAFC"))
        p.drawText(rect, Qt.AlignCenter, text)


def target_window(p: QPainter, typed: str, caret: bool) -> None:
    """Janela genérica de um editor de texto qualquer (o destino da digitação)."""
    rect = QRectF(36, 34, 452, 470)
    shadow = QColor(15, 23, 42, 30)
    for i in range(6):
        rounded(p, rect.adjusted(-i, -i + 4, i, i + 4), 12 + i, QColor(shadow.red(), shadow.green(),
                                                                         shadow.blue(), 6))
    rounded(p, rect, 12, QColor("#FFFFFF"), QPen(QColor("#DDE1EA"), 1))
    bar = QRectF(rect.x(), rect.y(), rect.width(), 40)
    path = QPainterPath()
    path.addRoundedRect(bar, 12, 12)
    path.addRect(QRectF(bar.x(), bar.y() + 20, bar.width(), 20))
    p.fillPath(path.simplified(), QColor("#F6F7FA"))
    p.setPen(QPen(QColor("#E6E8EF"), 1))
    p.drawLine(QPointF(rect.x(), rect.y() + 40), QPointF(rect.right(), rect.y() + 40))
    for i, c in enumerate(("#F87171", "#FBBF24", "#34D399")):
        p.setBrush(QColor(c))
        p.setPen(Qt.NoPen)
        p.drawEllipse(QPointF(rect.x() + 22 + i * 18, rect.y() + 20), 5.5, 5.5)
    p.setPen(QColor("#64748B"))
    p.setFont(QFont(FONT, 10))
    p.drawText(bar, Qt.AlignCenter, "mensagem.txt — Editor de texto")

    doc = QTextDocument()
    doc.setDefaultFont(QFont(FONT, 12))
    opt = QTextOption()
    opt.setWrapMode(QTextOption.WordWrap)
    doc.setDefaultTextOption(opt)
    doc.setTextWidth(rect.width() - 56)
    doc.setPlainText(typed)
    p.save()
    p.translate(rect.x() + 28, rect.y() + 64)
    ctx = QAbstractTextDocumentLayout.PaintContext()
    ctx.palette.setColor(QPalette.Text, QColor("#0F172A"))
    doc.documentLayout().draw(p, ctx)
    if caret:
        block = doc.lastBlock()
        layout = block.layout()
        pos = len(block.text())
        line = layout.lineForTextPosition(pos)
        if line.isValid():
            cx = line.cursorToX(pos)
            x = cx[0] if isinstance(cx, tuple) else cx
            y = layout.position().y() + line.y()
            h = line.height()
        else:
            x, y, h = 0, layout.position().y(), 20
        p.fillRect(QRectF(x + 1, y + 2, 2, h - 4), QColor("#4F46E5"))
    p.restore()


def scene(player_img: QImage, typed: str, caret: bool, step: str, text: str) -> QImage:
    img = QImage(W, H, QImage.Format_ARGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    background(p)
    target_window(p, typed, caret)
    dpr = player_img.devicePixelRatio()
    pw, ph = player_img.width() / dpr, player_img.height() / dpr
    scale = min(1.0, 540 / ph)
    p.drawImage(QRectF(W - pw * scale - 6, 8, pw * scale, ph * scale), player_img)
    caption(p, step, text)
    p.end()
    return img


def editor_scene(editor_img: QImage, step: str, text: str) -> QImage:
    img = QImage(W, H, QImage.Format_ARGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    background(p)
    dpr = editor_img.devicePixelRatio()
    ew, eh = editor_img.width() / dpr, editor_img.height() / dpr
    scale = min((W - 80) / ew, (H - 100) / eh)
    rect = QRectF((W - ew * scale) / 2, 18, ew * scale, eh * scale)
    clip = QPainterPath()
    clip.addRoundedRect(rect, 12, 12)
    for i in range(8):
        rounded(p, rect.adjusted(-i, -i + 6, i, i + 6), 12 + i, QColor(15, 23, 42, 5))
    p.setClipPath(clip)
    p.drawImage(rect, editor_img)
    p.setClipping(False)
    rounded(p, rect, 12, Qt.transparent, QPen(QColor("#D6DAE4"), 1))
    caption(p, step, text)
    p.end()
    return img


# --------------------------------------------------------------------------- roteiro
def main() -> None:
    qapp, app = create_app([])
    app.store.set_option("theme", "light")
    editor, player = app.editor, app.player
    editor.resize(940, 700)
    frames = []  # (QImage, duração_ms)

    def add(img: QImage, ms: int) -> None:
        frames.append((img.copy(), ms))

    def pump():
        qapp.processEvents()

    # 1. editor vazio -> texto colado
    editor.set_text("")
    pump()
    add(editor_scene(to_image(editor), "1", "Cole o texto no Digita Fácil"), 1400)
    editor.set_text(TEXT)
    pump()
    add(editor_scene(to_image(editor), "1", "Cole o texto no Digita Fácil"), 1700)

    # 2. contagem
    player.load(TEXT)
    player.set_phase(Phase.COUNTDOWN)
    import time as _t
    player.show_countdown(3, False)
    for n in (3, 2, 1):
        player.ring._end = _t.monotonic() + n - 0.35  # anel e número do quadro
        player.update_progress(0, 0, 9)
        pump()
        add(scene(to_image(player), "", n % 2 == 0, "2", "Clique onde o texto deve ser digitado"), 650)
    player.ring.stop()

    # 3. digitando
    total = len(TEXT)
    player.set_phase(Phase.TYPING)
    pause_at = int(total * 0.55)
    pos = 0
    elapsed = 0.0
    while pos < pause_at:
        pos = min(pause_at, pos + 4)
        elapsed += 0.08 * 4
        player.update_progress(pos, elapsed, (total - pos) * 0.055)
        pump()
        add(scene(to_image(player), TEXT[:pos], True, "3", "O texto é digitado sozinho, como se fosse você"), 70)

    # 4. pausa
    player.set_phase(Phase.PAUSED)
    player.update_progress(pos, elapsed, (total - pos) * 0.055)
    pump()
    paused = to_image(player)
    for i in range(6):
        add(scene(paused, TEXT[:pos], i % 2 == 0, "4", "Pause, continue ou cancele quando quiser (F8 / F9)"), 450)

    # 5. continua até o fim
    player.set_phase(Phase.TYPING)
    while pos < total:
        pos = min(total, pos + 4)
        elapsed += 0.08 * 4
        player.update_progress(pos, elapsed, (total - pos) * 0.055)
        pump()
        add(scene(to_image(player), TEXT[:pos], True, "3", "O texto é digitado sozinho, como se fosse você"), 70)

    # 6. concluído
    player.set_done_summary(total, elapsed)
    player.set_phase(Phase.DONE)
    player.update_progress(total, elapsed, 0)
    pump()
    done = to_image(player)
    for i in range(4):
        add(scene(done, TEXT, i % 2 == 0, "", "Pronto! Grátis e de código aberto"), 700)

    # --- GIF
    DOCS.mkdir(exist_ok=True)
    pil_frames = []
    for img, _ in frames:
        rgba = img.convertToFormat(QImage.Format_RGBA8888)
        im = Image.frombytes("RGBA", (rgba.width(), rgba.height()), bytes(rgba.constBits()))
        pil_frames.append(im.convert("RGB"))
    # paleta própria por quadro: cores fiéis sem pontilhado
    quantized = [f.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
                 for f in pil_frames]
    out = DOCS / "demo.gif"
    quantized[0].save(out, save_all=True, append_images=quantized[1:],
                      duration=[ms for _, ms in frames], loop=0, optimize=True, disposal=1)
    print(f"{out} — {len(frames)} quadros, {out.stat().st_size / 1024:.0f} KB")

    # --- imagem de divulgação (1280x640)
    social(player_img=paused)
    app.hotkeys.stop()


def social(player_img: QImage) -> None:
    SW, SH = 1280, 640
    img = QImage(SW, SH, QImage.Format_ARGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    g = QLinearGradient(0, 0, SW, SH)
    g.setColorAt(0, QColor("#1E1B4B"))
    g.setColorAt(0.6, QColor("#312E81"))
    g.setColorAt(1, QColor("#1D4ED8"))
    p.fillRect(0, 0, SW, SH, g)
    logo = icons.logo_pixmap(112).toImage()
    p.drawImage(QRectF(84, 120, 112, 112), logo)
    p.setPen(QColor("#FFFFFF"))
    f = QFont(FONT, 54)
    f.setWeight(QFont.Bold)
    p.setFont(f)
    p.drawText(QRectF(84, 250, 700, 90), Qt.AlignLeft | Qt.AlignVCenter, "Digita Fácil")
    f = QFont(FONT, 22)
    p.setFont(f)
    p.setPen(QColor("#C7D2FE"))
    p.drawText(QRectF(86, 340, 640, 120), Qt.AlignLeft | Qt.TextWordWrap,
               "Cole um texto e ele é digitado sozinho em qualquer programa do Windows.")
    f = QFont(FONT, 15)
    f.setWeight(QFont.DemiBold)
    p.setFont(f)
    x = 86
    for tag in ("Pausar", "Continuar", "Cancelar", "Grátis"):
        w = p.fontMetrics().horizontalAdvance(tag) + 36
        rounded(p, QRectF(x, 480, w, 42), 21, QColor(255, 255, 255, 30))
        p.setPen(QColor("#E0E7FF"))
        p.drawText(QRectF(x, 480, w, 42), Qt.AlignCenter, tag)
        x += w + 12
    dpr = player_img.devicePixelRatio()
    pw, ph = player_img.width() / dpr, player_img.height() / dpr
    scale = 560 / ph
    p.drawImage(QRectF(SW - pw * scale - 70, (SH - ph * scale) / 2, pw * scale, ph * scale), player_img)
    p.end()
    img.save(str(DOCS / "social-preview.png"))
    print(DOCS / "social-preview.png")


if __name__ == "__main__":
    main()
