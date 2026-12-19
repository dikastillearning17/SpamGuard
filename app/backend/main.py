import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, make_asgi_app

URL = os.getenv("MODEL_SERVICE_URL", "http://localhost:8002").rstrip("/")
REQ = Counter("backend_requests_total", "Request"); ERR = Counter("backend_errors_total", "Error")
LAT = Histogram("backend_request_seconds", "Latency")
app = FastAPI(title="SpamGuard Backend API")
app.mount("/metrics", make_asgi_app())

class Input(BaseModel):
    text: str = Field(min_length=1, max_length=10000)

async def call(method, path, timeout, **kw):
    try:
        async with httpx.AsyncClient(timeout=timeout) as c:
            r = await c.request(method, URL + path, **kw)
            r.raise_for_status()
            return r.json()
    except httpx.TimeoutException:
        ERR.inc(); raise HTTPException(504, "Model service timeout")
    except httpx.HTTPError:
        ERR.inc(); raise HTTPException(502, "Model service tidak dapat dihubungi")

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/ready")
async def ready(): return await call("GET", "/ready", 2)

@app.post("/api/analyze")
async def analyze(p: Input):
    if not p.text.strip(): raise HTTPException(422, "Teks SMS tidak boleh kosong")
    REQ.inc()
    with LAT.time():
        return await call("POST", "/predict", 10, json={"text": p.text})
