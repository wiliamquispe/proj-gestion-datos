# Plan 05 — Persistencia, registro, inferencia, monitoreo y pipelines

Referencias: §1 (requisitos 9–12), §3.4–3.6, §5.4–5.5, §7 (gobierno, trazabilidad, monitoreo), §2 (peticiones posteriores: `models`, `promote`, `exclude_values`).
Directorio: `labs/clase_01/sis-mlops/`.

## Persistencia — requisito 9

- [ ] 1. Escribe `persistence/joblib_manager.py`: `ModelBundle` (dataclass: `strategy`, `feature_engineer`, `feature_names`,
      `config_snapshot`, `metadata`), `save_bundle(bundle, dir)` → `model.joblib` + `model.ubj` + `metadata.json`, y `load_bundle(dir)`.
- [ ] 2. En `metadata.json` guarda: métricas, parámetros, features, fechas del entrenamiento (`datetime.now(UTC)`), rango de periodos,
      versión del paquete y versiones de xgboost, pandas y python.
      Guarda también `models/holdout_predictions.parquet`.

## Registro champion/challenger — requisito 10

- [ ] 3. Escribe `persistence/model_registry.py` con `LocalModelRegistry`:
      - `models/registry/registry.json` y carpetas `v0001/`, `v0002/`…;
      - métodos `register(bundle_dir, metrics)`, `list_versions()`, `champion()`, `promote(version)` y `should_promote(new, current, tolerance)`.
      Se promueve solo si el WAPE nuevo es menor que `champion × (1 − promotion_tolerance)`.
- [ ] 4. Escribe `persistence/mlflow_pyfunc.py` con `MLflowModelRegistry` (Adapter): experimento `sis-atenciones-forecast`, log de
      params, métricas y artefactos, modelo registrado `sis-xgb-atenciones` y alias `champion` al promover.
      En local: `MLFLOW_TRACKING_URI=sqlite:///mlruns.db`. Si MLflow falla y `mlflow.required: false`, registra un WARNING y continúa.
- [ ] 5. Escribe `ModelRegistryService` (fachada): registro local + MLflow + subida opcional del bundle a MinIO (`artifacts.upload_to_minio`).
- [ ] 6. Conecta `python main.py register`, `python main.py models` (tabla de versiones, marcando el champion) y `python main.py promote N`.

## Inferencia — requisito 11 (parte 1)

- [ ] 7. Escribe `inference/predictor.py` con `Predictor`:
      - carga el champion (si no hay, `ModelNotFoundError` con «Ejecute primero: python main.py train / register»);
      - hace **pronóstico recursivo multi-mes**, donde cada predicción alimenta los lags siguientes;
      - limita el horizonte a `max_horizon`;
      - aplica `inference.exclude_values` (el nivel `0` se entrena pero no se publica).
- [ ] 8. Conecta `python main.py predict --horizon 3`, que genera `reports/predictions/forecast_<YYYYMM>_h<H>.{csv,parquet}`.

## Monitoreo — requisito 12

- [ ] 9. Escribe `monitoring/data_drift.py`: PSI por variable (umbral 0,2) y KS (p < 0,05), comparando la ventana actual
      (`current_window_months`) con la de entrenamiento. Hay drift si la proporción de variables con drift supera `drift_share_threshold`.
- [ ] 10. Escribe `monitoring/model_performance.py`: degradación del WAPE reciente frente al de `metadata.json`
       (> `max_metric_degradation`).
- [ ] 11. Conecta `python main.py monitor [--retrain]`, que genera `reports/monitoring/monitoring_report.json`.
       Con `--retrain`, si hay drift o degradación, lanza el pipeline de entrenamiento y registro.

## Pipelines — §3.5

- [ ] 12. Escribe `pipelines/steps.py`:
       - `PipelineContext(config, hyperparameters, settings, state, options)` para la inyección de dependencias;
       - `StageStore` (lee y escribe artefactos en disco);
       - `PipelineStep(ABC)` y un `...Step` por cada etapa.
- [ ] 13. Escribe `pipelines/training_pipeline.py` (`ingest → validate → [eda] → preprocess → features → [optimize] → train → evaluate → [register]`)
       e `inference_pipeline.py`. Envuelve cada fallo en `PipelineError(step=...)`.
- [ ] 14. Conecta `python main.py pipeline [--eda] [--optimize] [--no-register]`.

## Verificación y cierre

- [ ] 15. Desde cero (`rm -rf datasets/{raw,interim,processed}/* models/* reports/* experiments/*`, sin borrar los `.gitkeep`):
       `python main.py seed && python main.py pipeline --eda --optimize` → código 0, y `models/registry/v0001/` existe como champion.
- [ ] 16. `python main.py pipeline` por segunda vez → se crea `v0002`. Promoción: solo si mejora. Comprueba la decisión en el log.
- [ ] 17. `python main.py models` lista las dos versiones. Después, `python main.py promote 1` cambia el champion. Déjalo como estaba al terminar.
- [ ] 18. `python main.py predict --horizon 3`: el CSV no contiene filas con `nivel_eess = 0` y tiene 3 meses por serie publicada.
- [ ] 19. `python main.py monitor` genera el reporte sin error.
- [ ] 20. `mlruns.db` existe y `mlflow` lista el experimento (comando de Python, sin levantar la interfaz).
- [ ] 21. `ruff check`, `ruff format --check` y `mypy` en verde.
- [ ] 22. Commit: `feat: agregar persistencia, registro, inferencia y monitoreo`.
- [ ] 23. Envía el resumen a sumo (incluye la salida de `models` y las primeras filas del forecast) y espera su OK.
