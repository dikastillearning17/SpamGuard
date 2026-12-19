import os
from contextlib import asynccontextmanager
from pathlib import Path
import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, make_asgi_app
from model.preprocess import load_normalizer, normalize_text

DIR = Path(os.getenv("ARTIFACT_DIR", "model/artifacts"))
state = {}
REQ = Counter("model_requests_total", "Prediksi"); ERR = Counter("model_errors_total", "Error")
LAT = Histogram("model_prediction_seconds", "Latency")

@asynccontextmanager
async def lifespan(app):
    state.update(model=joblib.load(DIR/"model.joblib"), vec=joblib.load(DIR/"vectorizer.joblib"),
                 norm=load_normalizer(DIR/"key_norm.csv"))
    yield

app = FastAPI(title="SpamGuard AI Model Service", lifespan=lifespan)
app.mount("/metrics", make_asgi_app())

class Input(BaseModel):
    text: str = Field(min_length=1, max_length=10000)

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/ready")
def ready():
    if "model" not in state: raise HTTPException(503, "Model belum dimuat")
    return {"status": "ready"}

@app.post("/predict")
def predict(p: Input):
    if not p.text.strip(): raise HTTPException(422, "SMS tidak boleh kosong")
    REQ.inc()
    try:
        with LAT.time():
            x = state["vec"].transform([normalize_text(p.text, state["norm"])])
            prob = state["model"].predict_proba(x)[0]
        return {"label": str(state["model"].classes_[prob.argmax()]), "confidence": float(prob.max())}
    except Exception:
        ERR.inc(); raise HTTPException(500, "Prediksi gagal")
