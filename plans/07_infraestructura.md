# Plan 07 — Infraestructura: Docker, Compose, DVC, Airflow, CI/CD y check_deploy

Referencias: §3.7, §5.5, §9.2–9.7, §12. **Lee primero «Adaptaciones» en `00_LEEME.md`**: en Contabo, MinIO es el contenedor `minio`
de la red externa `plataforma`.
Directorio: `labs/clase_01/sis-mlops/`.

## Dockerfile — §9.2

- [ ] 1. Escribe un `Dockerfile` multi-stage con:
      - `# syntax=docker/dockerfile:1.7` y `ARG PYTHON_VERSION=3.12`;
      - etapa `builder` con `pip wheel` del paquete;
      - etapa `runtime` con `python:3.12-slim`, `libgomp1` y `curl`;
      - las variables `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`, `SIS_PROJECT_ROOT=/app` y `SIS_ENV=production`;
      - usuario `appuser` con UID 1000 y `chown` de `datasets models reports experiments logs`;
      - etiquetas `org.opencontainers.image.*`;
      - `EXPOSE 8010` y `HEALTHCHECK` con `curl -fsS http://127.0.0.1:8010/health`;
      - `CMD` que sirve la API.
- [ ] 2. Escribe `docker/mlflow.Dockerfile` (mlflow<3, sqlalchemy<2.1, boto3, psycopg opcional) y `docker/airflow.Dockerfile`
      (imagen oficial de Airflow 2.x con el paquete instalado, o el mismo runtime + airflow standalone; elige la opción más simple que funcione y justifícala en un comentario).

## docker-compose.yml — §9.3, adaptado a Contabo

- [ ] 3. Usa `name: sis-mlops` y el ancla `x-sis-mlops-common: &sis-mlops-common` con:
      - imagen `${SIS_IMAGE:-sis-mlops:latest}` y `env_file: .env`;
      - volúmenes `./datasets ./models ./reports ./experiments ./logs` y `./config:ro`;
      - `networks: [default, plataforma]`.
- [ ] 4. Define los servicios:
      - `api` (`sis-mlops-api`, restart unless-stopped, `127.0.0.1:${API_PORT:-8010}:8010`);
      - `trainer` (perfil `jobs`, entrypoint `python main.py`);
      - `mlflow` (`sis-mlops-mlflow`, `127.0.0.1:${MLFLOW_PORT:-5000}:5000`, backend SQLite en volumen nombrado y artefactos en
        `s3://${MLFLOW_BUCKET}` con `MLFLOW_S3_ENDPOINT_URL=http://minio:9000`);
      - `airflow` (perfil `airflow`, `127.0.0.1:8080:8080`, `TZ=America/Lima`);
      - `minio` + `minio-init` (perfil `local-minio`, solo para desarrollo local).
- [ ] 5. Declara la red `plataforma` como `external: true`. En **local**, el perfil `local-minio` necesita esa red: documenta que en local
      se crea con `docker network create plataforma` y que entonces `MINIO_ENDPOINT=minio:9000` apunta al MinIO local del perfil.
- [ ] 6. Mantén `extra_hosts: host.docker.internal:host-gateway` por compatibilidad, con un comentario que diga que en Contabo no se usa.
- [ ] 7. Todos los puertos ligados a `127.0.0.1`. Ningún secreto escrito en el compose.

## DVC — §9.5

- [ ] 8. Escribe `dvc.yaml` con una etapa por comando (`ingest`, `validate`, `preprocess`, `features`, `train`, `evaluate`), con `deps`, `params`
      (apuntando a secciones de `config/config.yaml`), `outs` y `metrics`/`plots` con `cache: false`.
      No inicialices el remoto de DVC; solo `dvc.yaml` válido (verifica con `dvc dag` si instalas el extra `dvc`).

## Airflow — §9.6

- [ ] 9. Escribe `airflow/dags/sis_mlops_dags.py` con tres DAGs (`sis_mlops_training` `0 3 5 * *`, `sis_mlops_monitoring` semanal y
      `sis_mlops_batch_inference` mensual), hechos con `BashOperator` → `cd $PROJECT && python main.py <comando>`.
      `default_args`: retries 1, retry_delay 10 min, execution_timeout 3 h; además `catchup=False` y tags.
- [ ] 10. Verifica que el DAG compila: `python -c "import ast; ast.parse(open('airflow/dags/sis_mlops_dags.py').read())"`.

## CI/CD — §9.4

- [ ] 11. Escribe `.github/workflows/sis-mlops-deploy.yml` **en la raíz del repo** (`labs/clase_01/.github/workflows/`), con:
      - disparadores `push` a `main` con `paths: sis-mlops/**`, `pull_request` y `workflow_dispatch` (entradas `entrenar`, `optimizar`);
      - `concurrency` con `cancel-in-progress: false`;
      - job `ci`: ruff, format, mypy y pytest --cov;
      - job `deploy` (solo `main`, environment production): appleboy/ssh-action, `git reset --hard $SHA`, comprobar `.env`, compose build/up,
        entrenamiento opcional, healthcheck **dentro del contenedor** (`docker compose exec -T api curl …`) con reintentos e `image prune`;
      - secrets `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` y `VPS_PORT`, y la variable `VPS_REPO_PATH`.
- [ ] 12. Escribe `sis-mlops/.gitlab-ci.yml`: lint → test → build → deploy (manual, SSH), con reportes JUnit y Cobertura.
- [ ] 13. Valida la sintaxis YAML de los dos archivos con `python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" <archivo>`.

## check_deploy.sh — §9.7

- [ ] 14. Escribe `check_deploy.sh`, un script de **solo lectura** (`set -euo pipefail`, salida con ✔/✘ y código ≠ 0 si algo falla) que revisa:
       - los archivos del proyecto y los restos copiados desde Windows (`.venv`, `__pycache__`, CRLF);
       - que `.env` exista con permisos 600, sin imprimir su contenido;
       - el dueño UID 1000 de las carpetas montadas;
       - Docker y Compose;
       - que la red `plataforma` exista y que el contenedor `minio` esté arriba;
       - los puertos 8010, 5000 y 8080 libres en 127.0.0.1 (o ya ocupados por `sis-mlops-*`);
       - la conexión al bucket desde un contenedor de la red `plataforma`.
       Pásalo por `bash -n` y por `shellcheck` si está disponible.

## Verificación local y cierre

- [ ] 15. `docker build -t sis-mlops:latest .` termina bien. La imagen corre como UID 1000: `docker run --rm sis-mlops:latest id -u` → `1000`.
- [ ] 16. Prueba de humo local:
       - crea la red con `docker network create plataforma` si no existe;
       - levanta `docker compose --profile local-minio up -d minio minio-init`;
       - ejecuta `docker compose run --rm trainer seed` y luego `docker compose run --rm trainer pipeline` (con `SIS_DATA_SOURCE=local`);
       - levanta `docker compose up -d api`;
       - comprueba que `docker compose exec -T api curl -fsS http://127.0.0.1:8010/health` responde `model_loaded: true`.
- [ ] 17. Baja todo con `docker compose --profile local-minio --profile jobs down` (el volumen local de MinIO se puede borrar; es de pruebas).
- [ ] 18. Commits:
       - `feat: agregar despliegue con Docker Compose, MLflow, Airflow y DVC`;
       - `chore: agregar script de verificación del despliegue en el VPS`;
       - `feat: agregar despliegue automatizado al VPS con GitHub Actions`.
- [ ] 19. Envía el resumen a sumo y espera su OK **antes de tocar Contabo**.
