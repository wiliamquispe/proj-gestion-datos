"""Degradación de la métrica del modelo."""

from __future__ import annotations


class PerformanceMonitor:
    """Dispara reentrenamiento si empeora > 15 %."""

    def run(self) -> None:
        """Ejecuta la responsabilidad del componente."""
        raise NotImplementedError("Simulado: ver plans/")
