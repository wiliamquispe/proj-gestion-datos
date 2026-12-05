# Plan 03 — Módulo `data/`: sintéticos, repositorios, ingesta, validación, preprocesamiento, EDA

Referencias: §1 (requisitos 1–4 y 13), §2 (esquema Silver), §3.4 (Repository/Adapter), §3.6 (artefactos), §5.4, §12.
Directorio: `labs/clase_01/sis-mlops/`.

## Generador sintético (`data/synthetic.py`) — requisito 13

- [ ] 1. Escribe `SyntheticDataGenerator`, que genera Parquet con **exactamente las 21 columnas `str` de §2**
      (ano, mes "01".."12", region, provincia, ubigeo_distrito, distrito, cod_unidad_ejecutora, desc_unidad_ejecutora,
      cod_ipress, ipress, nivel_eess ∈ {0,I,II,III}, plan_seguro, cod_servicio, desc_servicio, sexo, grupo_edad,
      atenciones y las 4 columnas de linaje `_anio_origen`, `_semestre_origen`, `_archivo_origen`, `_archivo_interno`).
- [ ] 2. Construye una señal realista por serie `region × nivel_eess` (25 regiones del Perú × 4 niveles):
      - tendencia, estacionalidad anual, ruido y el choque COVID (caída en abril–junio de 2020);
      - el nivel `0` con volúmenes ínfimos y ruidosos (reproduce la lección del MAPE de §12).
- [ ] 3. Inyecta los problemas de calidad de §2/§12:
      - tildes inconsistentes (`ÁNCASH`/`ANCASH`, `JUNÍN`/`JUNIN`);
      - `provincia`/`distrito` vacíos (~1 %);
      - algunos `atenciones` no numéricos o negativos (~0,1 %);
      - filas duplicadas;
      - el último mes incompleto (~40 % del volumen normal).
- [ ] 4. Escribe con particiones `anio=YYYY/semestre=S/atenciones_sis_YYYY/part-NNN-NNNNN.parquet` (§5.4), desde 2017-01
      hasta 2025-12, y añade un `_SUCCESS.json` por año.
      Tamaño por defecto: ~1–2 M filas en total, parametrizable con `--rows-per-file` y `--years`. Fija la semilla con `random_state`.
- [ ] 5. Conecta el comando `python main.py seed [--output datasets/source]`.

## Repositorios y adaptador MinIO

- [ ] 6. Crea `data/minio_client.py` con `MinioStorage` (Adapter del SDK `minio`): `list_objects(prefix, suffix)`,
      `download(...)`, `upload_file(...)` y `ensure_bucket(...)`. Toma las credenciales de `EnvSettings` (`SecretStr.get_secret_value()`
      solo al construir el cliente). Envuelve los errores en `DataSourceError`.
- [ ] 7. En `data/ingestion.py`, define el contrato `DataRepository(Protocol)` (`list_files()` y `read_file(path, columns)`),
      con dos implementaciones: `LocalParquetRepository` (glob de `data.local.pattern`) y `MinioParquetRepository`.
      Ambas **ignoran todo lo que no sea `*.parquet`**. Añade la factory `build_repository(config, settings)`.

## Ingesta — requisito 1

- [ ] 8. Escribe `DataIngestor`, que por cada archivo:
      - lee solo las columnas necesarias (proyección: año, mes, grupos y objetivo);
      - convierte `atenciones` a número (`errors="coerce"`);
      - **pre-agrega por `ano, mes, region, nivel_eess`** antes de concatenar;
      - nunca carga el dataset completo en memoria.
- [ ] 9. Genera `IngestionReport` (dataclass con `save`/`to_dict`) con archivos leídos, filas leídas, filas agregadas, filas no
      numéricas y duración. Salidas: `datasets/raw/atenciones_raw.parquet` y `reports/ingestion/ingestion_report.json`.

## Validación — requisito 2

- [ ] 10. Escribe `DataValidator` con las comprobaciones: columnas requeridas, ratio de nulos, objetivo numérico y no negativo,
       duplicados, `min_rows`, `min_months` y continuidad temporal (meses faltantes por serie).
       Genera `ValidationReport` en `reports/validation/validation_report.json`.
       Con `fail_on_error: true`, lanza `DataValidationError(report=...)`.

## Preprocesamiento — requisito 4

- [ ] 11. Escribe `Preprocessor`, que hace lo siguiente:
       - normaliza el texto (mayúsculas, `strip`, `strip_accents`) para que ÁNCASH y ANCASH sean una sola región;
       - descarta los inválidos y los reporta con su conteo y motivo;
       - quita duplicados;
       - completa con 0 los meses vacíos por serie;
       - detecta y descarta el último mes si su volumen es menor que `incomplete_month_ratio` × la mediana;
       - recorta outliers con IQR (`factor`) por serie.
       Salidas: `datasets/interim/atenciones_mensual.parquet` y `reports/preprocessing/preprocessing_report.json`.
       El periodo se construye con `ano` + `mes` en la constante `PERIOD_COLUMN`.

## EDA — requisito 3

- [ ] 12. Escribe `data/eda.py`, que produce:
       - `reports/eda/eda_summary.json`;
       - `reports/eda/eda_report.md`;
       - los PNG `01_tendencia_mensual.png`, `02_estacionalidad.png`, `03_distribucion_por_nivel.png` y `04_top_regiones.png`,
         con títulos y ejes en español y `matplotlib` en backend `Agg`.

## Etapas en la CLI

- [ ] 13. Conecta `ingest`, `validate`, `preprocess` y `eda`. Cada etapa lee del disco lo que produjo la anterior. Si falta, el error
       debe ser exactamente: `No existe <ruta>. Ejecute primero: python main.py <comando>` (§3.5).

## Verificación y cierre

- [ ] 14. Ejecuta en orden: `python main.py seed`, `ingest`, `validate`, `preprocess` y `eda`. Todos terminan con código 0.
- [ ] 15. Comprueba en los reportes que:
       - las filas agregadas son muchas menos que las leídas;
       - el preprocesamiento reporta la unificación de tildes (25 regiones finales, no más);
       - se detectó y descartó el último mes incompleto;
       - hay inválidos reportados.
- [ ] 16. En una carpeta temporal vacía, `python main.py validate` sin datos falla con código 1 y el mensaje «Ejecute primero».
- [ ] 17. `ruff check`, `ruff format --check` y `mypy` en verde.
- [ ] 18. Commit: `feat: agregar módulo de datos (sintéticos, ingesta, validación, EDA)`.
- [ ] 19. Envía el resumen a sumo (incluye filas leídas y agregadas y el resumen de validación) y espera su OK.
