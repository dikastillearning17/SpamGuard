
import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Menambahkan folder backend ke Python path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from main import app
from routes import prediction as prediction_route
from schemas.prediction import PredictionResponse


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_predict_rejects_empty_text():
    response = client.post(
        "/predict",
        json={"text": ""}
    )

    assert response.status_code == 422


def test_predict_rejects_whitespace_text():
    response = client.post(
        "/predict",
        json={"text": "   "}
    )

    assert response.status_code == 422


def test_predict_when_ai_service_unavailable(monkeypatch):
    async def mock_predict_sms(text):
        raise prediction_route.AIServiceUnavailable(
            "AI Service tidak dapat dihubungi."
        )

    monkeypatch.setattr(
        prediction_route,
        "predict_sms",
        mock_predict_sms
    )

    response = client.post(
        "/predict",
        json={"text": "Halo, apa kabar?"}
    )

    assert response.status_code == 503


def test_predict_with_valid_ai_response(monkeypatch):
    async def mock_predict_sms(text):
        assert text == "Halo, apa kabar?"

        return PredictionResponse(
            prediction="ham",
            confidence=0.98
        )

    monkeypatch.setattr(
        prediction_route,
        "predict_sms",
        mock_predict_sms
    )

    response = client.post(
        "/predict",
        json={"text": "Halo, apa kabar?"}
    )

    assert response.status_code == 200
    assert response.json()["prediction"] == "ham"
    assert response.json()["confidence"] == 0.98
