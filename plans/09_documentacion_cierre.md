# Plan 09 — Documentación y cierre

Referencias: §1 (entregables), §3.1 (plantilla de ADR), §11 (checklist).
Directorio: `labs/clase_01/sis-mlops/`.

## Documentación

- [ ] 1. Escribe `README.md` (español) con estas secciones:
      - descripción y arquitectura (diagramas mermaid de §3.2 y §3.7, **adaptados**: MinIO como contenedor de la red `plataforma`,
        Caddy en lugar de Kong, sin publicación externa);
      - estructura de carpetas;
      - datos (esquema de las 21 columnas y aviso de que son **sintéticos**);
      - instalación con uv y Python 3.12;
      - comandos CLI;
      - metodología (features sin fuga, split temporal, baselines, WAPE);
      - API (endpoints y ejemplos curl);
      - despliegue en Contabo (pasos reales del plan 08 y túnel SSH);
      - plan por fases.
- [ ] 2. Escribe `docs/PROMPT_Y_ARQUITECTURA.md` con:
      - el algoritmo y por qué se eligió XGBoost;
      - las ADR, al menos estas cuatro:
        - ADR-001, monolito modular;
        - ADR-002, MinIO en la red `plataforma` en vez de `host.docker.internal`;
        - ADR-003, Python 3.12 con uv;
        - ADR-004, despliegue con `git archive` mientras no haya remoto;
      - los diagramas;
      - el prompt maestro con los marcadores **rellenados**;
      - los **resultados reales**, locales y del servidor: tabla WAPE modelo frente a baselines, R² y métricas por nivel;
      - los experimentos probados y descartados, por ejemplo `log1p` y `random_forest`, con cifras.
      No copies los resultados de sis-mlops original como si fueran propios.
- [ ] 3. Cada cifra del README y de `docs/` debe salir de un reporte JSON real (`reports/evaluation/evaluation_report.json`).
      Cita la ruta.

## Checklist §11

- [ ] 4. Copia el checklist de §11 al final del README como «Estado del proyecto» y marca `[x]` solo lo verificado.
      Lo que quede pendiente se marca `[ ]` con una nota.
- [ ] 5. Vuelve a ejecutar en local: `ruff check .`, `ruff format --check .`, `mypy` y `pytest --cov` → todo en verde.

## Persistencia del contexto

- [ ] 6. Crea `labs/clase_01/AGENTS.md` (español, breve) con:
      - qué es el lab;
      - dónde están la plantilla, los planes y el proyecto;
      - cómo se ejecuta;
      - el estado del despliegue en Contabo (ruta, puertos, contenedores);
      - decisiones no obvias (red `plataforma`, credenciales tomadas de `/root/playing/jupyter.env`, puertos 8010/5000/8080);
      - pendientes.
      Ningún secreto.

## Cierre

- [ ] 7. Commit: `docs: agregar README y documento de arquitectura`.
- [ ] 8. Envía a sumo el resumen final: lista de commits (`git log --oneline`), estado del checklist y pendientes.
