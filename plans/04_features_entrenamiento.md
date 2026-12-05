# Plan 04 — Features, entrenamiento, optimización y evaluación

Referencias: §1 (requisitos 5–8), §2 (requisitos 5–8 de sis-mlops), §3.4 (Strategy/Factory), §7 (buenas prácticas de ML).
Directorio: `labs/clase_01/sis-mlops/`.

## Features (`features/feature_engineering.py`) — requisito 5

- [ ] 1. Escribe `FeatureEngineer`, con `fit` / `transform` / `fit_transform` y atributos aprendidos con sufijo `_` (`feature_names_`, categorías).
      Por serie `region × nivel_eess`, ordenado por periodo, calcula:
      - lags `[1,2,3,6,12]`;
      - media y desviación móviles `[3,6,12]`;
      - EWM (`ewm_alpha`);
      - media expansiva;
      - momentum (`lag1 - lag2`, `lag1 / lag12`);
      - calendario cíclico (`sin`/`cos` del mes) y año;
      - `region` y `nivel_eess` como `category`.
- [ ] 2. Evita la fuga de información: toda ventana se calcula sobre la serie **desplazada `horizon`** (fila *t* solo usa datos hasta *t − horizon*).
      Descarta el calentamiento si `drop_warmup` está activo.
- [ ] 3. Salidas: `datasets/processed/features.parquet` y `datasets/processed/feature_engineer.joblib`. Conecta `python main.py features`.

## Partición (`training/split.py`) — requisito 6

- [ ] 4. Escribe `temporal_split(df, validation_months, test_months)`, que devuelve train / validación / test por periodo, **nunca aleatorio**.
- [ ] 5. Escribe `expanding_window_folds(df, n_folds, fold_months)` para la CV de ventana expansiva.

## Estrategias (`training/trainer.py`) — Strategy + Factory

- [ ] 6. Define el contrato `ModelStrategy(ABC)` (`name: ClassVar[str]`, `fit(X, y, X_val, y_val)`, `predict(X)`, `best_iteration`, `save_native(path)`).
- [ ] 7. Implementa `XGBoostStrategy` (`enable_categorical=True`, `tree_method=hist`, early stopping con `early_stopping_rounds`,
      formato nativo `model.ubj`) y `RandomForestStrategy` (codifica las categóricas internamente; formato nativo `n/a` o joblib).
- [ ] 8. Escribe `ModelFactory.create(algorithm, params)`; si el algoritmo no existe, lanza `ConfigurationError`.
- [ ] 9. Escribe `Trainer`: split temporal, entrenamiento con early stopping en validación, evaluación en test y luego, si
      `refit_on_full_data`, reentrenamiento con todo el histórico usando `best_iteration`. Las predicciones van con `np.clip(…, 0, None)`.
      Soporta `target_transform: none|log1p`.

## Evaluación (`training/evaluator.py`) — requisito 8

- [ ] 10. Implementa las métricas MAE, RMSE, MAPE (ignorando y=0), sMAPE, **WAPE** (Σ|y−ŷ|/Σ|y|) y R².
- [ ] 11. Implementa los baselines naive (último valor) y seasonal naive (mismo mes del año anterior) sobre el mismo test.
- [ ] 12. Escribe `reports/evaluation/`: `evaluation_report.json` (modelo frente a baselines), `metrics_by_group.csv` y los PNG
       `real_vs_predicho.png`, `importancia_variables.png` y `residuos.png`.
       Conecta `python main.py train` (guarda la salida temporal, que el plan 05 persistirá) y `python main.py evaluate`.

## Optimización (`training/optimization.py`) — requisito 7

- [ ] 13. Escribe `HyperparameterOptimizer` con Optuna (TPE con `seed=random_state` y `MedianPruner`), que lee `search_space` del YAML
       (`type: int|float|categorical`, `log`) y optimiza la métrica principal con la CV de ventana expansiva.
- [ ] 14. Salidas: `experiments/best_params.json` y `experiments/optuna_trials.csv`. Si `best_params.json` existe, `train` lo usa.
       Conecta `python main.py optimize --n-trials N`.

## Verificación y cierre

- [ ] 15. Ejecuta `python main.py features` y verifica que no hay NaN en las features después del calentamiento.
- [ ] 16. Prueba la fuga de información en un script temporal: cambia el valor de `atenciones` en el último periodo de una serie
       y comprueba que las features de **ese mismo periodo** no cambian.
- [ ] 17. `python main.py optimize --n-trials 5`, luego `train` y luego `evaluate` → código 0.
- [ ] 18. En `evaluation_report.json`, el WAPE de XGBoost debe ser **menor** que el del mejor baseline.
       Si no lo es, no lo maquilles: repórtalo a sumo con las cifras.
- [ ] 19. Revisa `metrics_by_group.csv`: el nivel `0` debería concentrar los peores MAPE (lección §12). Anota lo que observes.
- [ ] 20. Con `model.algorithm: random_forest` (override temporal), `train` también funciona. Después vuelve a `xgboost`.
- [ ] 21. `ruff check`, `ruff format --check` y `mypy` en verde.
- [ ] 22. Commit: `feat: agregar features, entrenamiento y evaluación`.
- [ ] 23. Envía a sumo un resumen con la tabla de métricas (modelo frente a baselines) y espera su OK.
