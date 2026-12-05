"""Esquemas Pydantic de la API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class PredictRequest(BaseModel):
    horizon: int = Field(default=3, ge=1, le=12)
    region: str | None = None
    nivel_eess: str | None = None


class ForecastItem(BaseModel):
    periodo: str
    region: str
    nivel_eess: str
    prediccion: float


class PredictResponse(BaseModel):
    predictions: list[ForecastItem]
