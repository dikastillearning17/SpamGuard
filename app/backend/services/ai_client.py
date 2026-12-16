
import httpx
from pydantic import ValidationError

from core.config import AI_SERVICE_URL, AI_SERVICE_TIMEOUT
from schemas.prediction import PredictionResponse


class AIServiceError(Exception):
    """Kesalahan umum ketika berkomunikasi dengan AI Service."""


class AIServiceTimeout(AIServiceError):
    """AI Service tidak merespons sesuai batas waktu."""


class AIServiceUnavailable(AIServiceError):
    """AI Service tidak dapat dihubungi."""


class AIServiceInvalidResponse(AIServiceError):
    """Respons AI Service tidak sesuai kontrak."""


async def predict_sms(text: str) -> PredictionResponse:
    url = f"{AI_SERVICE_URL}/predict"

    try:
        async with httpx.AsyncClient(
            timeout=AI_SERVICE_TIMEOUT
        ) as client:
            response = await client.post(
                url,
                json={"text": text}
            )

            response.raise_for_status()

            result = response.json()

            return PredictionResponse.model_validate(result)

    except httpx.TimeoutException as exc:
        raise AIServiceTimeout(
            "AI Service tidak merespons dalam batas waktu."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise AIServiceError(
            f"AI Service mengembalikan HTTP {exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:
        raise AIServiceUnavailable(
            "Tidak dapat terhubung ke AI Service."
        ) from exc

    except (ValueError, ValidationError) as exc:
        raise AIServiceInvalidResponse(
            "Format respons AI Service tidak valid."
        ) from exc
