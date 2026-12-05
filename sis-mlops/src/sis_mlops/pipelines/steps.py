"""Etapas del pipeline y contexto de inyección de dependencias."""

from __future__ import annotations


class PipelineStep:
    """Contrato de cada etapa."""

    def run(self) -> None:
        """Ejecuta la responsabilidad del componente."""
        raise NotImplementedError("Simulado: ver plans/")
