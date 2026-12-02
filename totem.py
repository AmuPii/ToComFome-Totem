"""Ponto de entrada na raiz do repositório para abrir o Totem (pywebview)."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from totem_app.launcher import run_totem  # noqa: E402

if __name__ == "__main__":
    run_totem()
