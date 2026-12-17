"""Gera ``assets/icon.ico`` (16–256 px) a partir de ``assets/logo.svg``.

Uso: python tools/build_icon.py
"""

import sys
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ASSETS = Path(__file__).resolve().parents[1] / "src" / "digita_facil" / "assets"
SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def main() -> None:
    QGuiApplication(sys.argv)
    renderer = QSvgRenderer(QByteArray((ASSETS / "logo.svg").read_bytes()))
    images = []
    for size in SIZES:
        img = QImage(size, size, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.Antialiasing)
        renderer.render(painter, QRectF(0, 0, size, size))
        painter.end()
        images.append(img)
    try:  # Pillow grava um .ico com todos os tamanhos
        from PIL import Image
        pil = [Image.frombytes("RGBA", (i.width(), i.height()),
                               bytes(i.convertToFormat(QImage.Format_RGBA8888).constBits()))
               for i in images]
        pil[-1].save(ASSETS / "icon.ico", sizes=[(s, s) for s in SIZES], append_images=pil[:-1])
    except ImportError:
        images[-1].save(str(ASSETS / "icon.ico"))
    print(f"Gerado {ASSETS / 'icon.ico'}")


if __name__ == "__main__":
    main()
