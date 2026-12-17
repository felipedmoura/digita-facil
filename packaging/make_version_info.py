"""Gera o arquivo de versão do Windows (propriedades do .exe) a partir do pacote."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
init = (ROOT / "src" / "digita_facil" / "__init__.py").read_text(encoding="utf-8")
version = re.search(r'__version__ = "([^"]+)"', init).group(1)
nums = tuple(int(x) for x in (version.split(".") + ["0"] * 4)[:4])

TEMPLATE = f"""# Gerado por packaging/make_version_info.py
VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('041604B0', [
      StringStruct('CompanyName', 'Digita Fácil'),
      StringStruct('FileDescription', 'Digita Fácil — digita textos automaticamente'),
      StringStruct('FileVersion', '{version}'),
      StringStruct('InternalName', 'DigitaFacil'),
      StringStruct('LegalCopyright', 'Licença MIT'),
      StringStruct('OriginalFilename', 'DigitaFacil.exe'),
      StringStruct('ProductName', 'Digita Fácil'),
      StringStruct('ProductVersion', '{version}')])]),
    VarFileInfo([VarStruct('Translation', [1046, 1200])])
  ]
)
"""
out = ROOT / "build" / "version_info.txt"
out.parent.mkdir(exist_ok=True)
out.write_text(TEMPLATE, encoding="utf-8")
print(out)
sys.exit(0)
