"""Atalho para abrir o Digita Fácil com dois cliques (sem console)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from digita_facil.app import main  # noqa: E402

main()
