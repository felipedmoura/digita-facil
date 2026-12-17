# -*- mode: python ; coding: utf-8 -*-
# Build: python packaging/make_version_info.py && pyinstaller packaging/DigitaFacil.spec --noconfirm
from pathlib import Path

ROOT = Path(SPECPATH).parent
SRC = ROOT / "src"

a = Analysis(
    [str(ROOT / "packaging" / "entry.py")],
    pathex=[str(SRC)],
    datas=[(str(SRC / "digita_facil" / "assets"), "digita_facil/assets")],
    hiddenimports=["PySide6.QtSvg"],
    excludes=["tkinter", "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick",
              "PySide6.QtPdf", "PySide6.QtOpenGL", "PySide6.QtDBus"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="DigitaFacil",
    icon=str(SRC / "digita_facil" / "assets" / "icon.ico"),
    version=str(ROOT / "build" / "version_info.txt"),
    console=False,
    upx=False,
    disable_windowed_traceback=False,
)
