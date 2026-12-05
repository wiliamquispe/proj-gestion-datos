# Plan 08 — Despliegue en el VPS Contabo

Requisito previo: OK de sumo al plan 07.
SSH: `ssh -i ~/.ssh/contabo_ed25519 -o BatchMode=yes root@161.97.152.85 "<cmd>"` (lo abreviamos como `$SSH`).
**Prohibido**: tocar contenedores, volúmenes o redes que no sean `sis-mlops-*`; reiniciar `minio`, `caddy` o `jupyter`; borrar objetos
existentes de MinIO; imprimir secretos; publicar puertos en `0.0.0.0`; modificar Caddy.

## Preparación

- [ ] 1. Comprueba los puertos con `$SSH "ss -tlnp | grep -E ':(8010|5000|8080)\b' || echo libres"`. Si alguno está ocupado, para y avisa a sumo.
- [ ] 2. Comprueba la red y MinIO: `$SSH "docker network inspect plataforma >/dev/null && docker ps --filter name=^minio$ --format '{{.Status}}'"`.
- [ ] 3. Crea `/u01/sis-mlops` en el servidor. Envía el código desde git, sin `.venv` ni datos:
      `git -C labs/clase_01 archive HEAD sis-mlops | $SSH "tar -x -C /u01"`.
      Luego crea las carpetas montadas y dales dueño UID 1000: `chown -R 1000:1000 /u01/sis-mlops/{datasets,models,reports,experiments,logs}`.

## Secretos (en el servidor, sin imprimir)

- [ ] 4. Crea `/u01/sis-mlops/.env` en el servidor a partir de `.env.example`, con un script remoto que **no muestre valores**.
      El script hace lo siguiente:
      - toma `MINIO_ACCESS` y `MINIO_SECRET` de `/root/playing/jupyter.env` y los escribe como `MINIO_ACCESS_KEY` y `MINIO_SECRET_KEY`;
      - fija `MINIO_ENDPOINT=minio:9000`, `SIS_ENV=production`, `SIS_DATA_SOURCE=minio`, `MLFLOW_TRACKING_URI=http://mlflow:5000`
        y `API_PORT=8010`;
      - genera `API_KEY` con `openssl rand -hex 32`;
      - aplica `chmod 600`.
      Comprueba solo que las claves existen: `grep -c '^MINIO_ACCESS_KEY=.\+' .env`.

## Datos sintéticos en MinIO (simula la capa Silver)

- [ ] 5. Desde un contenedor efímero de la red `plataforma` (con la imagen del proyecto, una vez construida en el paso 7), comprueba si existen los buckets
      `analitica-datos` y `mlflow` y si hay objetos bajo `silver/sis/`.
      - Si `silver/sis/` **ya tiene objetos**: para y avisa a sumo; no sobrescribas nada.
      - Si no existe: crea los buckets que falten (`MinioStorage.ensure_bucket`).

## Construcción y arranque

- [ ] 6. Ejecuta `bash check_deploy.sh` en el servidor. Debe pasar todo, salvo los puntos que dependen de la imagen todavía no construida.
- [ ] 7. Construye y levanta los servicios: `cd /u01/sis-mlops && docker compose build && docker compose up -d mlflow api`.
- [ ] 8. Siembra los datos sintéticos y súbelos a `s3://analitica-datos/silver/sis/` con el comando `seed` (añade la opción
      `--upload` si no existe: genera localmente y sube conservando las particiones y `_SUCCESS.json`). Hazlo con
      `docker compose run --rm trainer seed --upload`.
- [ ] 9. Ejecuta el primer entrenamiento **contra MinIO**: `docker compose run --rm trainer pipeline --eda --optimize`.
      Los reportes deben quedar en `/u01/sis-mlops/reports/` y el run en MLflow.
- [ ] 10. Recarga y comprueba la salud **dentro del contenedor**: `docker compose exec -T api curl -fsS http://127.0.0.1:8010/health`
       → `model_loaded: true`. Si no, haz `POST /model/reload` con la API key (léela del `.env` en el servidor sin imprimirla).
- [ ] 11. Prueba la predicción desde el host: `$SSH "curl -fsS -X POST 127.0.0.1:8010/predict -H 'Content-Type: application/json' -d '{\"horizon\":3}' | head -c 600"`.
- [ ] 12. Comprueba que MLflow responde: `$SSH "curl -fsS 127.0.0.1:5000/health"`. Los artefactos deben estar en el bucket `mlflow`
       (lista los objetos sin mostrar las credenciales).
- [ ] 13. Opcional, solo si los pasos 7–12 están en verde: levanta Airflow con `docker compose --profile airflow up -d airflow` y comprueba que
       los 3 DAGs aparecen (`docker compose exec airflow airflow dags list | grep sis_mlops`). Si da problemas, déjalo apagado y anótalo.
- [ ] 14. Ejecuta `bash check_deploy.sh` de nuevo → todo ✔.

## Verificación de seguridad y cierre

- [ ] 15. `$SSH "ss -tlnp | grep -E ':(8010|5000|8080)'"` → todos en `127.0.0.1`, ninguno en `0.0.0.0`.
- [ ] 16. Los contenedores ajenos siguen arriba con el mismo uptime: `docker ps --format '{{.Names}} {{.Status}}'`.
- [ ] 17. Si cambiaste código para que el despliegue funcione, hazlo en local, ejecuta las pruebas, haz commit
       `fix: …` o `chore: ajustar despliegue en el VPS Contabo` y vuelve a desplegar con `git archive`.
       Nunca dejes en el servidor cambios que no estén en git.
- [ ] 18. Envía a sumo un resumen con la salida de `/health`, un extracto de `/predict`, `docker compose ps`, las métricas del run en el servidor
       y el comando de túnel para el usuario:
       `ssh -i ~/.ssh/contabo_ed25519 -L 8010:127.0.0.1:8010 -L 5000:127.0.0.1:5000 root@161.97.152.85`.
       Espera su OK.
