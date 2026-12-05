"""Logging centralizado: consola + archivo rotativo."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
NOISY = ("urllib3", "botocore", "matplotlib", "alembic", "PIL", "git", "httpx")


def setup_logging(level: str = "INFO", log_dir: Path = Path("logs")) -> None:
    """Configura consola y archivo rotativo (10 MB × 5). Idempotente."""
    root = logging.getLogger()
    if root.handlers:
        return
    log_dir.mkdir(parents=True, exist_ok=True)
    root.setLevel(level)
    formatter = logging.Formatter(FORMAT)
    console = logging.StreamHandler()
    file = RotatingFileHandler(log_dir / "sis_mlops.log", maxBytes=10_000_000,
                               backupCount=5, encoding="utf-8")
    for handler in (console, file):
        handler.setFormatter(formatter)
        root.addHandler(handler)
    for name in NOISY:
        logging.getLogger(name).setLevel(logging.WARNING)
    logging.captureWarnings(True)


def get_logger(name: str) -> logging.Logger:
    """Devuelve el logger del módulo."""
    return logging.getLogger(name)
