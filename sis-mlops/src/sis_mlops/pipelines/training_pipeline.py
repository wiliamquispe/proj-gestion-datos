"""ingest → validate → preprocess → features → train → evaluate → register."""

from __future__ import annotations


class TrainingPipeline:
    """Encadena las etapas."""

    def run(self) -> None:
        """Ejecuta la responsabilidad del componente."""
        raise NotImplementedError("Simulado: ver plans/")
