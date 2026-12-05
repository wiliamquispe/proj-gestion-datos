"""API FastAPI: /health, /model/info, /predict, /model/reload."""

from fastapi import FastAPI, HTTPException

from sis_mlops.api.schemas import HealthResponse, PredictRequest, PredictResponse

app = FastAPI(title="SIS MLOps API", version="0.1.0")


@app.get("/health", response_model=HealthResponse, tags=["sistema"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=False)


@app.get("/model/info", tags=["modelo"])
def model_info() -> dict:
    raise HTTPException(status_code=503, detail="Modelo no disponible (proyecto simulado)")


@app.post("/predict", response_model=PredictResponse, tags=["modelo"])
def predict(request: PredictRequest) -> PredictResponse:
    raise HTTPException(status_code=503, detail="Modelo no disponible (proyecto simulado)")


@app.post("/model/reload", tags=["modelo"])
def reload_model() -> dict:
    raise HTTPException(status_code=503, detail="Modelo no disponible (proyecto simulado)")
