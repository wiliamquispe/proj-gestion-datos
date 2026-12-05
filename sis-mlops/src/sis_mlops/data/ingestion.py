"""Ingesta escalable: Repository local/MinIO + proyección y pre-agregación."""

from __future__ import annotations


class DataIngestor:
    """Lee cada Parquet con proyección de columnas y pre-agrega por mes."""

    def run(self) -> None:
        """Ejecuta la responsabilidad del componente."""
        raise NotImplementedError("Simulado: ver plans/")
