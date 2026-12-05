# Planes de ejecución — `sis-mlops` (lab clase 01, GID)

**Planifica:** sumo (Claude) · **Ejecuta:** kano (Antigravity) · **Fuente:** `../PLANTILLA_NUEVO_PROYECTO_MLOPS.md`

Objetivo: construir el proyecto `sis-mlops` siguiendo la plantilla, con los **valores de ejemplo de la
plantilla** (SIS), **datos sintéticos** (no hay acceso al MinIO original `analitica-datos`) y
**despliegue en el VPS Contabo**.

## Protocolo de trabajo (kano)

- [ ] 1. Ejecuta los planes **en orden** (`01_…` → `09_…`), un archivo cada vez.
- [ ] 2. Al terminar cada paso, cámbialo de `- [ ]` a `- [x]` en el propio archivo del plan.
- [ ] 3. Si un paso no se puede cumplir, márcalo `- [!]` y añade debajo una línea `> BLOQUEO: <motivo>`.
      No inventes un atajo que cambie el diseño; avisa a sumo.
- [ ] 4. Al cerrar cada archivo de plan, envía a sumo por hcom un resumen breve con: pasos hechos,
      salida de las verificaciones (resumida) y bloqueos. **Espera el OK de sumo** antes del siguiente plan.
- [ ] 5. Haz un commit **local** por plan, con el mensaje que indica el plan (Conventional Commits en
      español, sin líneas `Co-Authored-By`, según §10 de la plantilla). **Nunca** `git push`.

## Reglas obligatorias

- Raíz del proyecto: `labs/clase_01/sis-mlops/` (el repo git ya existe en `labs/clase_01/`).
- Estándares: secciones **3 a 10** de la plantilla son obligatorias. Ante una duda, manda la plantilla;
  ante una diferencia con la realidad del servidor, mandan las «Adaptaciones» de abajo.
- Identificadores en inglés; docstrings, logs, mensajes, reportes y documentación en **español**.
- **Secretos**: nunca imprimir ni escribir en archivos versionados contraseñas o claves (MinIO, API key).
  Solo en `.env` (ignorado por git) y en el servidor con `chmod 600`. Nada de `cat .env`.
- No ejecutar nada destructivo en Contabo fuera de `/u01/sis-mlops` y de los contenedores `sis-mlops-*`.
  No tocar los contenedores existentes (jupyter, minio, qdrant, caddy, yachay-postgres, n8n, grafana…).
- No entregar nada sin ejecutarlo: cada plan termina con verificaciones que deben pasar.

## Valores de los marcadores (§1 de la plantilla)

| Marcador | Valor |
|---|---|
| `{{PROYECTO}}` | `sis-mlops` |
| `{{PAQUETE}}` | `sis_mlops` |
| `{{PREFIJO_ENV}}` | `SIS_` |
| `{{DOMINIO}}` | atenciones mensuales del SIS (Perú) |
| `{{TIPO_PROBLEMA}}` | regresión sobre series de tiempo |
| `{{ALGORITMO}}` / `{{ALGORITMO_ALT}}` | XGBoost Regressor / Random Forest |
| `{{BUCKET}}` / `{{PREFIJO}}` | `analitica-datos` / `silver/sis/` |
| `{{ESQUEMA}}` | 21 columnas `str` (ver §2 de la plantilla) |
| `{{OBJETIVO}}` | `atenciones` |
| `{{GRANULARIDAD}}` | `region × nivel_eess` |
| `{{METRICA}}` | WAPE |
| `{{SERVIDOR}}` | Contabo Ubuntu 24.04 (`161.97.152.85`), `/u01/sis-mlops` |

## Adaptaciones a la realidad (verificado por sumo el 2026-12-05)

**Local (Linux):**
- Solo existe Python 3.14 del sistema y no hay `pip` global. MLflow 2.x podría no soportar 3.14, así que
  se usa **Python 3.12 con `uv`** (ver plan 01).
- Docker 29 está instalado, pero **falta el plugin de compose**. Se instala con `sudo -n apt-get install -y docker-compose-v2`
  (o `docker-compose-plugin`); `sudo -n apt-get` está permitido.

**Contabo (`ssh -i ~/.ssh/contabo_ed25519 -o BatchMode=yes root@161.97.152.85`):**
- Tiene Docker 29.8, Compose v5.5 y Python 3.12.3. Hay 47 GiB de RAM y 453 GB libres.
- **MinIO NO es un servicio systemd**: es el contenedor `minio` en la red Docker externa **`plataforma`**.
  Por eso los contenedores de `sis-mlops` se unen a `plataforma` y usan `MINIO_ENDPOINT=minio:9000`, **no**
  `host.docker.internal`. No hace falta tocar `ufw`.
- Las credenciales de MinIO están en `/root/playing/jupyter.env` (`MINIO_ACCESS`, `MINIO_SECRET`). Se copian
  al `.env` del proyecto **en el servidor**, con un script que no las imprima.
- El proxy es Caddy (80/443), no Kong. **No se publica** la API hacia fuera: el acceso es por túnel SSH.
- El puerto 8000 del host está ocupado (gunicorn) y 22/80/443 también. Puertos elegidos, todos en `127.0.0.1`:
  API **8010**, MLflow **5000**, Airflow **8080**. Hay que verificarlos de nuevo con `ss -tlnp` antes de desplegar.
- `/u01` no existe: se crea.
- No hay remoto git, así que el despliegue se hace con `git archive HEAD | ssh … tar -x`. Sigue siendo
  «desplegar desde Git, no copiar carpetas» (lección §12). El workflow de GitHub Actions y `.gitlab-ci.yml`
  quedan como archivos válidos, sin activar.

## Índice de planes

| # | Archivo | Resultado | Commit |
|---|---|---|---|
| 01 | `01_entorno_y_estructura.md` | venv 3.12, esqueleto, pyproject, config | `chore: configurar proyecto sis-mlops (dependencias, config y estructura)` |
| 02 | `02_nucleo_config_cli.md` | settings, logging, excepciones, CLI | `feat: agregar núcleo de configuración, logging y CLI` |
| 03 | `03_datos.md` | sintéticos, repositorios, ingesta, validación, preproceso, EDA | `feat: agregar módulo de datos (sintéticos, ingesta, validación, EDA)` |
| 04 | `04_features_entrenamiento.md` | features, split, Strategy, Optuna, evaluación | `feat: agregar features, entrenamiento y evaluación` |
| 05 | `05_persistencia_inferencia_monitoreo.md` | bundle, registro, MLflow, predicción, drift, pipelines | `feat: agregar persistencia, registro, inferencia y monitoreo` |
| 06 | `06_api_pruebas_calidad.md` | FastAPI, pruebas, ruff/mypy, notebook, Postman | `test: agregar pruebas unitarias y de extremo a extremo del pipeline` |
| 07 | `07_infraestructura.md` | Dockerfile, compose, DVC, Airflow, CI, check_deploy | `feat: agregar despliegue con Docker Compose, MLflow, Airflow y DVC` |
| 08 | `08_despliegue_contabo.md` | proyecto corriendo en el VPS | `chore: ajustar despliegue en el VPS Contabo` (solo si hubo cambios) |
| 09 | `09_documentacion_cierre.md` | README, docs, checklist §11 | `docs: agregar README y documento de arquitectura` |
