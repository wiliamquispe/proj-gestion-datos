"""Punto de entrada único de la CLI."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sis_mlops.cli import app  # noqa: E402

if __name__ == "__main__":
    app()
