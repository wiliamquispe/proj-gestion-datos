# Prompt y arquitectura

## ADR-001: monolito modular
- Contexto: un equipo pequeño, un servidor, un modelo.
- Decisión: un paquete Python con módulos por responsabilidad.
- Alternativas descartadas: microservicios (sobrecosto operativo).
- Consecuencias: despliegue simple; los módulos se pueden separar después.

## ADR-002: MinIO en una red Docker compartida
- Contexto: MinIO corre como contenedor en el servidor.
- Decisión: unir los servicios a la red externa `plataforma` y usar `minio:9000`.
- Consecuencias: no hace falta exponer MinIO al host ni abrir `ufw`.

## Algoritmo
XGBoost Regressor como modelo global (una serie por región × nivel EESS), con Random Forest
como alternativa vía Strategy. Métrica principal WAPE.

## Resultados
Pendiente: el proyecto está simulado; no hay resultados reales todavía.
