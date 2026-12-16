
from fastapi import FastAPI

from routes.health import router as health_router
from routes.prediction import router as prediction_router


app = FastAPI(
    title="SpamGuard Backend API",
    description="Backend API untuk aplikasi klasifikasi SMS SpamGuard",
    version="0.1.0"
)

# Mendaftarkan router
app.include_router(health_router)
app.include_router(prediction_router)


@app.get("/")
def root():
    return {
        "message": "SpamGuard Backend API",
        "status": "running"
    }
