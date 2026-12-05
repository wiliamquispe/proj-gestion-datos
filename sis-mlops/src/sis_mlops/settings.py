"""Configuración tipada (Pydantic): YAML versionado + .env para secretos."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SplitConfig(_StrictModel):
    validation_months: int = Field(gt=0)
    test_months: int = Field(gt=0)
    cv_folds: int = Field(ge=2)


class ModelConfig(_StrictModel):
    algorithm: Literal["xgboost", "random_forest"] = "xgboost"
    target_transform: Literal["none", "log1p"] = "none"
    early_stopping_rounds: int = 50
    refit_on_full_data: bool = True


class EvaluationConfig(_StrictModel):
    primary_metric: Literal["mae", "rmse", "mape", "smape", "wape", "r2"] = "wape"
    promotion_tolerance: float = Field(default=0.0, ge=0.0)


class AppConfig(_StrictModel):
    """Raíz de config/config.yaml (resto de secciones: ver plans/02)."""

    model_config = ConfigDict(extra="allow")
    split: SplitConfig
    model: ModelConfig
    evaluation: EvaluationConfig


class EnvSettings(BaseSettings):
    """Variables de entorno; los secretos nunca se registran en logs."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    sis_env: Literal["development", "test", "staging", "production"] = "development"
    sis_data_source: Literal["local", "minio"] | None = None
    minio_endpoint: str = "localhost:9000"
    minio_access_key: SecretStr = SecretStr("")
    minio_secret_key: SecretStr = SecretStr("")
    minio_secure: bool = False
    mlflow_tracking_uri: str = "sqlite:///mlruns.db"
    api_key: SecretStr | None = None
    log_level: str = "INFO"


@lru_cache(maxsize=1)
def get_config() -> AppConfig:
    """Carga y valida config/config.yaml."""
    raise NotImplementedError("Simulado: ver plans/02_nucleo_config_cli.md")


@lru_cache(maxsize=1)
def get_settings() -> EnvSettings:
    """Carga las variables de entorno."""
    return EnvSettings()
