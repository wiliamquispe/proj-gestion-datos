# sis-mlops

Pronóstico de **atenciones mensuales del SIS (Perú)** con XGBoost, desde la capa Silver de un
data lake en MinIO hasta una API de predicción, con orquestación, registro de modelos y monitoreo.

> **Estado: esqueleto simulado.** Este repositorio reproduce la *estructura, la configuración y los
> contratos* definidos en la plantilla MLOps del curso (Gestión e Ingeniería de Datos, UNMSM,
> clase 01). Las funciones son *stubs* documentados (`NotImplementedError`): no se ha entrenado
> ningún modelo ni desplegado nada. Los planes de construcción completos están en `plans/`.

## Arquitectura

Monolito modular (src layout) con los patrones Pipeline, Strategy, Factory, Repository,
Adapter, Dependency Injection y Configuration.

```mermaid
flowchart LR
    S["MinIO · silver/sis/"] -->|proyección + pre-agregación| D["data/"]
    D --> F["features/"] --> T["training/"] --> P["persistence/"] --> I["inference/"] --> A["api/"]
    P --> M["monitoring/"]
    P -.-> MLF["MLflow"]
    AF["Airflow"] -.->|CLI| D
```

## Estructura

```
config/            config.yaml · hyperparameters.yaml
src/sis_mlops/     data · features · training · persistence · inference · monitoring · pipelines · api
tests/             unitarias + extremo a extremo
airflow/dags/      DAGs de entrenamiento, monitoreo e inferencia batch
docker/            Dockerfiles de MLflow y Airflow
plans/             planes de ejecución por fases (checklists)
```

## Comandos (diseño)

```bash
python main.py seed | ingest | validate | eda | preprocess | features
python main.py optimize --n-trials 30
python main.py train | evaluate | register | models | promote 2
python main.py predict --horizon 3
python main.py monitor --retrain
python main.py pipeline --eda --optimize
python main.py serve        # API en 127.0.0.1:8010
```

## Metodología

- Features sin fuga (lags 1,2,3,6,12; medias móviles; EWM; calendario cíclico).
- Partición temporal train/validación/test; CV de ventana expansiva con Optuna.
- Métrica principal **WAPE**, comparada contra baselines *naive* y *seasonal naive*.
- Registro champion/challenger: se promueve solo si mejora el WAPE.
- Monitoreo con PSI + Kolmogorov-Smirnov y degradación de la métrica.

## Despliegue (diseño)

Docker Compose en un VPS Ubuntu 24.04 (`/u01/sis-mlops`), uniendo los contenedores a la red
donde corre MinIO; puertos solo en `127.0.0.1` (API 8010, MLflow 5000, Airflow 8080) y acceso
por túnel SSH.

## Estado del proyecto

- [x] Estructura de carpetas, `pyproject.toml`, configuración YAML y `.env.example`
- [x] Contratos de módulos (clases y firmas documentadas)
- [x] Dockerfile, docker-compose, DVC, DAGs y CI como plantillas
- [ ] Implementación de la lógica (ver `plans/02`–`06`)
- [ ] Pruebas en verde con datos sintéticos
- [ ] Despliegue en el servidor (ver `plans/08`)
