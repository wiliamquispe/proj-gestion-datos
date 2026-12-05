"""Jerarquía de excepciones de dominio."""

from __future__ import annotations


class SisMlopsError(Exception):
    """Base de todas las excepciones del proyecto."""


class ConfigurationError(SisMlopsError):
    """Configuración inválida (YAML o variables de entorno)."""


class DataSourceError(SisMlopsError):
    """Fallo al leer la fuente de datos (MinIO o disco)."""


class DataValidationError(SisMlopsError):
    """Los datos no cumplen las reglas de calidad."""

    def __init__(self, message: str, report: dict | None = None) -> None:
        super().__init__(message)
        self.report = report or {}


class ModelNotFoundError(SisMlopsError):
    """No hay modelo champion registrado."""


class PipelineError(SisMlopsError):
    """Fallo en una etapa del pipeline."""

    def __init__(self, message: str, step: str = "", original: Exception | None = None) -> None:
        super().__init__(message)
        self.step = step
        self.original = original
