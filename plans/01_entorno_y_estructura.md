# Plan 01 — Entorno y estructura

Referencias de la plantilla: §4 (carpetas), §6.1 y §6.5 (pyproject, herramientas), §8 (YAML y .env), §10 (.gitignore).
Directorio de trabajo: `labs/clase_01/`.

## Entorno

- [ ] 1. Crea el venv de arranque y, dentro, instala `uv`: `python3 -m venv /tmp/uvboot && /tmp/uvboot/bin/pip install uv`.
- [ ] 2. Crea `sis-mlops/` y dentro el venv del proyecto con Python 3.12: `/tmp/uvboot/bin/uv python install 3.12`
      y luego `/tmp/uvboot/bin/uv venv --python 3.12 sis-mlops/.venv`.
      Verifica con `sis-mlops/.venv/bin/python --version`, que debe dar 3.12.x.
- [ ] 3. Instala el plugin de compose en local: `sudo -n apt-get install -y docker-compose-v2`
      (si no existe, usa `docker-compose-plugin`). Verifica con `docker compose version`.

## Estructura

- [ ] 4. Crea el árbol completo de §4 dentro de `sis-mlops/`: carpetas `config/`, `datasets/{source,raw,interim,processed}`,
      `docker/`, `docs/`, `experiments/`, `logs/`, `models/`, `notebooks/`, `postman/`, `reports/`, `airflow/dags/`,
      `src/sis_mlops/{data,features,training,persistence,inference,monitoring,pipelines,api}/` (cada una con `__init__.py`)
      y `tests/`. Pon `.gitkeep` en las carpetas de datos y artefactos.
- [ ] 5. Escribe `src/sis_mlops/__init__.py`, con docstring y `__version__ = "0.1.0"`.
- [ ] 6. Escribe `pyproject.toml`:
      - nombre `sis-mlops`, `requires-python = ">=3.11"`, src layout (setuptools o hatchling);
      - script de consola `sis-mlops = "sis_mlops.cli:app"`;
      - dependencias base: pandas, pyarrow, numpy, xgboost, scikit-learn, optuna, pydantic>=2, pydantic-settings,
        pyyaml, typer, fastapi, uvicorn[standard], joblib, minio, matplotlib, scipy, mlflow>=2.16,<3,
        sqlalchemy>=2.0,<2.1 (cada techo con un comentario que explique por qué, según §6.5 y §12);
      - extras: `dev` (pytest, pytest-cov, httpx, ruff, mypy, pre-commit, pandas-stubs, types-PyYAML),
        `notebooks` (jupyter, ipykernel) y `dvc` (dvc[s3]);
      - bloques `[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]` y `[tool.coverage.run]` **literales de §6.5**,
        con `<paquete>` = `sis_mlops`.
- [ ] 7. Genera `requirements.txt` y `requirements-dev.txt` a partir de `pyproject.toml`. No deben aportar nada que no esté ahí.
- [ ] 8. Instala el paquete: `cd sis-mlops && /tmp/uvboot/bin/uv pip install --python .venv/bin/python -e ".[dev,notebooks]"`.
      Si una dependencia falla en 3.12, apunta la versión y el error en `> BLOQUEO:` y avisa.

## Archivos de soporte

- [ ] 9. Crea `.editorconfig`, `.gitattributes` y `.pre-commit-config.yaml` tal como pide §6.5.
- [ ] 10. Crea `.gitignore` según §10: datos, modelos, reportes, experimentos y logs fuera (conservando los `.gitkeep`),
       además de `.env`, `.venv`, cachés, `mlruns`, `mlruns.db` y `*.db`.
- [ ] 11. Crea `.dockerignore` según §9.2.
- [ ] 12. Escribe `.env.example` como en §8.3, con estos cambios:
       - comentario `# en Docker (Contabo): minio:9000, red plataforma` junto a `MINIO_ENDPOINT`;
       - `API_PORT=8010`;
       - `MLFLOW_PORT=5000`.
       Valores de clave siempre `cambiar`. Copia `.env.example` a `.env` (local, sin secretos reales).

## Configuración

- [ ] 13. Escribe `config/config.yaml` con **todas** las secciones de §8.1 y los valores de sis-mlops:
       - `data.source: local`, `data.minio: {bucket: analitica-datos, prefix: silver/sis/}`;
       - `columns`: `year_column: ano`, `month_column: mes`, `target_column: atenciones`,
         `group_columns: [region, nivel_eess]`, `categorical_columns: [region, nivel_eess]`;
       - `features`: horizon 1, lags [1,2,3,6,12], rolling [3,6,12], ewm_alpha 0.3;
       - `split`: validation_months 6, test_months 6, cv_folds 3;
       - `evaluation`: `primary_metric: wape`, `promotion_tolerance: 0.0`;
       - `preprocessing`: `incomplete_month_ratio: 0.6`, `outliers: {method: iqr, factor: 3.0}`;
       - `inference`: `exclude_values: {nivel_eess: ["0"]}`;
       - `monitoring`: psi 0.2, ks 0.05, drift_share 0.3, degradation 0.15;
       - `mlflow`: `enabled: true`, `required: false`, `experiment_name: sis-atenciones-forecast`,
         `registered_model_name: sis-xgb-atenciones`, `champion_alias: champion`;
       - `api.port: 8010`.
       **Comenta el porqué** de cada valor no obvio (regla de §8.1).
- [ ] 14. Escribe `config/hyperparameters.yaml` como en §8.2, con `xgboost` y `random_forest`, cada uno con `params` y `search_space`.
- [ ] 15. Crea `main.py` en la raíz: añade `src/` a `sys.path` si el paquete no está instalado y llama a `sis_mlops.cli:app`.
       Por ahora puede fallar al importar la CLI; quedará resuelto en el plan 02.

## Verificación y cierre

- [ ] 16. `.venv/bin/python -c "import sis_mlops, xgboost, mlflow, optuna, fastapi; print(sis_mlops.__version__)"` → `0.1.0`.
- [ ] 17. `.venv/bin/python -c "import yaml; yaml.safe_load(open('config/config.yaml')); yaml.safe_load(open('config/hyperparameters.yaml'))"` termina sin error.
- [ ] 18. `git status` no muestra `.venv/`, `.env` ni datos.
- [ ] 19. Commit: `chore: configurar proyecto sis-mlops (dependencias, config y estructura)`.
- [ ] 20. Envía el resumen a sumo y espera su OK.
