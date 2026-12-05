"""CLI única con Typer: `python main.py <comando>`."""

from __future__ import annotations

import typer

from sis_mlops import __version__
from sis_mlops.logging_config import get_logger, setup_logging

app = typer.Typer(help="sis-mlops: pronóstico de atenciones del SIS", no_args_is_help=True)
logger = get_logger(__name__)


@app.callback()
def main() -> None:
    """Inicializa el logging."""
    setup_logging()


def _not_implemented(stage: str) -> None:
    logger.error("Etapa '%s' no implementada (proyecto simulado).", stage)
    raise typer.Exit(1)


@app.command("info")
def info_cmd() -> None:
    """Muestra versión y entorno (sin secretos)."""
    logger.info("sis-mlops %s", __version__)

@app.command("seed")
def seed_cmd() -> None:
    """Etapa `seed` (simulada)."""
    _not_implemented("seed")


@app.command("ingest")
def ingest_cmd() -> None:
    """Etapa `ingest` (simulada)."""
    _not_implemented("ingest")


@app.command("validate")
def validate_cmd() -> None:
    """Etapa `validate` (simulada)."""
    _not_implemented("validate")


@app.command("eda")
def eda_cmd() -> None:
    """Etapa `eda` (simulada)."""
    _not_implemented("eda")


@app.command("preprocess")
def preprocess_cmd() -> None:
    """Etapa `preprocess` (simulada)."""
    _not_implemented("preprocess")


@app.command("features")
def features_cmd() -> None:
    """Etapa `features` (simulada)."""
    _not_implemented("features")


@app.command("optimize")
def optimize_cmd() -> None:
    """Etapa `optimize` (simulada)."""
    _not_implemented("optimize")


@app.command("train")
def train_cmd() -> None:
    """Etapa `train` (simulada)."""
    _not_implemented("train")


@app.command("evaluate")
def evaluate_cmd() -> None:
    """Etapa `evaluate` (simulada)."""
    _not_implemented("evaluate")


@app.command("register")
def register_cmd() -> None:
    """Etapa `register` (simulada)."""
    _not_implemented("register")


@app.command("models")
def models_cmd() -> None:
    """Etapa `models` (simulada)."""
    _not_implemented("models")


@app.command("promote")
def promote_cmd() -> None:
    """Etapa `promote` (simulada)."""
    _not_implemented("promote")


@app.command("predict")
def predict_cmd() -> None:
    """Etapa `predict` (simulada)."""
    _not_implemented("predict")


@app.command("monitor")
def monitor_cmd() -> None:
    """Etapa `monitor` (simulada)."""
    _not_implemented("monitor")


@app.command("pipeline")
def pipeline_cmd() -> None:
    """Etapa `pipeline` (simulada)."""
    _not_implemented("pipeline")


@app.command("serve")
def serve_cmd() -> None:
    """Etapa `serve` (simulada)."""
    _not_implemented("serve")
