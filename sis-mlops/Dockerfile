# syntax=docker/dockerfile:1.7
ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-slim AS builder
WORKDIR /build
COPY pyproject.toml ./
COPY src ./src
RUN pip wheel --no-cache-dir --wheel-dir /wheels .

FROM python:${PYTHON_VERSION}-slim AS runtime
LABEL org.opencontainers.image.title="sis-mlops" \
      org.opencontainers.image.description="Pronóstico de atenciones del SIS"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 SIS_PROJECT_ROOT=/app SIS_ENV=production
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 curl \
    && rm -rf /var/lib/apt/lists/*
RUN useradd --uid 1000 --create-home appuser
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl && rm -rf /wheels
COPY main.py ./
COPY config ./config
RUN mkdir -p datasets models reports experiments logs && chown -R appuser:appuser /app
USER appuser
EXPOSE 8010
HEALTHCHECK --interval=30s --timeout=5s CMD curl -fsS http://127.0.0.1:8010/health || exit 1
CMD ["uvicorn", "sis_mlops.api.main:app", "--host", "0.0.0.0", "--port", "8010"]
