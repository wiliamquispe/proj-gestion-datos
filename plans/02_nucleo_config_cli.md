# Plan 02 — Núcleo: configuración, logging, excepciones y CLI

Referencias: §3.3 (raíz del paquete), §5 (nomenclaturas), §6.1–6.4, §9.1 (CLI).
Directorio: `labs/clase_01/sis-mlops/`. Python: `.venv/bin/python`.

## settings.py

- [ ] 1. Crea `_StrictModel(BaseModel)` con `ConfigDict(extra="forbid")`. A partir de él, define una clase `...Config` por cada
      sección de `config.yaml`: `ProjectConfig`, `PathsConfig`, `DataConfig` (con `MinioSourceConfig`, `LocalSourceConfig`,
      `ColumnsConfig`, `IngestionConfig`, `ValidationConfig`), `PreprocessingConfig` (con `OutliersConfig`), `FeaturesConfig`,
      `SplitConfig`, `ModelConfig`, `EvaluationConfig`, `MlflowConfig`, `ArtifactsConfig`, `InferenceConfig`,
      `MonitoringConfig` y `ApiConfig`, además de `AppConfig`, que las agrupa.
- [ ] 2. Añade las validaciones: `Field(ge/le/gt)` donde aplique, `Literal` para `source` (`local|minio`), `algorithm`
      (`xgboost|random_forest`), `primary_metric` (`mae|rmse|mape|smape|wape|r2`) y `target_transform` (`none|log1p`),
      y un `@model_validator` que exija `year_column`+`month_column` o `date_column`.
- [ ] 3. Crea `HyperparametersConfig` (`optimization` + `models: dict[str, ModelHyperparameters]`, con `params` y `search_space`).
- [ ] 4. Crea `EnvSettings(BaseSettings)`:
      - `sis_env: Literal["development","test","staging","production"]`, `sis_data_source`, `sis_project_root`, `sis_config_path`;
      - `minio_endpoint`, `minio_access_key: SecretStr`, `minio_secret_key: SecretStr`, `minio_secure`;
      - `mlflow_tracking_uri`, `mlflow_bucket`, `api_key: SecretStr | None` y `log_level`;
      - lectura de `.env`.
- [ ] 5. Escribe `find_project_root()`: busca `config/config.yaml` hacia arriba o usa `SIS_PROJECT_ROOT`. Resuelve las rutas de `paths` contra la raíz.
- [ ] 6. Crea los accesores `get_config()`, `get_settings()` y `get_hyperparameters()` con `@lru_cache(maxsize=1)`.
      Aplica el override `SIS_DATA_SOURCE` sobre `data.source`. Un YAML con una clave mal escrita debe lanzar `ConfigurationError`.

## exceptions.py y logging_config.py

- [ ] 7. Define en `exceptions.py` la jerarquía de §6.3: `SisMlopsError`, `ConfigurationError`, `DataSourceError`,
      `DataValidationError` (guarda `report`), `ModelNotFoundError` y `PipelineError` (guarda `step` y `original`).
- [ ] 8. Escribe `logging_config.py` según §6.4: `setup_logging(level, log_dir)` (idempotente), `get_logger(name)`,
      `RotatingFileHandler` de 10 MB × 5 en `logs/sis_mlops.log`, los loggers ruidosos en WARNING y `captureWarnings(True)`.

## cli.py

- [ ] 9. Crea la app Typer `app`, con callback que inicializa el logging, y los comandos de §9.1:
      `seed, ingest, validate, eda, preprocess, features, optimize, train, evaluate, register, models, promote,
      predict, monitor, pipeline, serve, info`.
      En este plan, solo `info` tiene lógica real: muestra la versión, el entorno, la fuente de datos, las rutas y el algoritmo,
      **nunca secretos**. Los demás comandos importan su etapa de forma diferida (`PLC0415`) y, mientras no exista,
      lanzan `PipelineError("Etapa no implementada aún")`.
- [ ] 10. Haz que la CLI capture `SisMlopsError`, registre el mensaje y salga con `typer.Exit(1)`, sin traza.
- [ ] 11. Asegúrate de que `main.py` funcione con y sin instalación.

## Verificación y cierre

- [ ] 12. `.venv/bin/python main.py info` muestra la configuración y termina con código 0.
- [ ] 13. Copia `config.yaml` a `/tmp/bad.yaml` y añade una clave inventada (`project: {nmae: x}`).
      `SIS_CONFIG_PATH=/tmp/bad.yaml .venv/bin/python main.py info` debe salir con código 1 y un mensaje claro en español.
- [ ] 14. `.venv/bin/ruff check src && .venv/bin/ruff format --check src && .venv/bin/mypy` → todo en verde.
- [ ] 15. `logs/sis_mlops.log` existe y no contiene ninguna clave.
- [ ] 16. Commit: `feat: agregar núcleo de configuración, logging y CLI`.
- [ ] 17. Envía el resumen a sumo y espera su OK.
