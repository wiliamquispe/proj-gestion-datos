# Plan 06 — API, pruebas, calidad, notebook y Postman

Referencias: §1 (requisito 11), §5.1 (tags en español), §5.5 (endpoints), §6.1 (`api/main.py` sin `from __future__`), §6.5–6.6, §2 (peticiones posteriores).
Directorio: `labs/clase_01/sis-mlops/`.

## API FastAPI — requisito 11 (parte 2)

- [ ] 1. Escribe `api/schemas.py` con `HealthResponse`, `ModelInfoResponse`, `PredictRequest` (`horizon` con `ge=1`, `le=max_horizon`,
      y filtros opcionales `region` y `nivel_eess`), `PredictResponse` (lista de `{periodo, region, nivel_eess, prediccion}`) y `ReloadResponse`.
- [ ] 2. Escribe `api/main.py` **sin** `from __future__ import annotations`. Debe tener:
      - `ModelService`, que carga el champion al arrancar (lifespan), con un lock al recargar;
      - `GET /health`, tag `sistema`; responde 200 aunque no haya modelo e indica `model_loaded`;
      - `GET /model/info`, tag `modelo`: versión, métricas y fecha;
      - `POST /predict`, tag `modelo`; devuelve 503 si no hay modelo;
      - `POST /model/reload`, tag `modelo`; protegido con la cabecera `X-API-Key` **solo si** `API_KEY` está definida
        (comparación con `secrets.compare_digest`).
- [ ] 3. Conecta `python main.py serve` (uvicorn con `api.host`/`api.port`; por defecto 127.0.0.1:8010).

## Pruebas — §6.6

- [ ] 4. Escribe `tests/conftest.py`. La config se aísla en `tmp_path` y se construye con `EnvSettings(_env_file=None, sis_env="test", sis_data_source="local")`.
      Además:
      - MLflow y la subida a MinIO quedan desactivados;
      - split y ventanas reducidos;
      - `n_estimators=120`;
      - datos generados con el sintético en tamaño pequeño;
      - se limpian las cachés `lru_cache` entre pruebas.
- [ ] 5. Escribe `tests/test_data.py`: ignora no-parquet, proyección y pre-agregación, la validación falla con datos malos,
      normalización de tildes, relleno de meses, detección del mes incompleto y recorte IQR.
- [ ] 6. Escribe `tests/test_modeling.py`: sin fuga en las features, split temporal sin solaparse, las dos estrategias de la Factory,
      métricas con valores conocidos (WAPE a mano), `should_promote` y versionado `v0001`/`v0002` del registro.
- [ ] 7. Escribe `tests/test_pipeline_e2e.py` (`@pytest.mark.integration`): pipeline completo → predict → API con `httpx`/`TestClient`
      (`/health`, `/model/info`, `/predict` y `/model/reload` con y sin API key → 401/200).
- [ ] 8. Meta: **≥ 25 pruebas** (sis-mlops tenía 28), todas en verde.

## Calidad

- [ ] 9. `.venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/mypy && .venv/bin/pytest --cov` → todo en verde. Anota la cobertura.
- [ ] 10. `git init` ya está hecho en `labs/clase_01`, así que `pre-commit` debe instalarse apuntando a esa raíz con `config` en
       `sis-mlops/.pre-commit-config.yaml`. Si complica, ejecuta `pre-commit run --all-files -c sis-mlops/.pre-commit-config.yaml` a mano
       y documéntalo. Debe pasar.

## Notebook y Postman (peticiones posteriores de §2)

- [ ] 11. Crea `notebooks/01_eda_silver_sis.ipynb`, que **reutilice el paquete** (`from sis_mlops.data...`), sin duplicar la lógica.
       Texto en español: carga, calidad, tendencias, estacionalidad y conclusiones. Ejecútalo con
       `jupyter nbconvert --to notebook --execute --inplace` sobre los datos sintéticos, sin errores.
- [ ] 12. Crea `postman/sis-mlops.postman_collection.json` con las 4 peticiones, la variable `{{base_url}}` = `http://127.0.0.1:8010`
       y `{{api_key}}` vacía.

## Verificación manual

- [ ] 13. Levanta `python main.py serve` en segundo plano. `curl -s 127.0.0.1:8010/health` y `curl -s -X POST 127.0.0.1:8010/predict -H 'Content-Type: application/json' -d '{"horizon":2}'`
       deben responder 200 con JSON válido. Detén el servidor.
- [ ] 14. Commits (dos):
       - `test: agregar pruebas unitarias y de extremo a extremo del pipeline` (API + tests);
       - `feat: agregar notebook de EDA de la capa Silver` (notebook + Postman).
- [ ] 15. Envía a sumo un resumen con el número de pruebas, la cobertura y las respuestas de curl. Espera su OK.
