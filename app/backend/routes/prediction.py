
from fastapi import APIRouter, HTTPException

from schemas.prediction import (
    PredictionRequest,
    PredictionResponse
)

from services.ai_client import (
    predict_sms,
    AIServiceError,
    AIServiceTimeout,
    AIServiceUnavailable,
    AIServiceInvalidResponse
)


router = APIRouter(tags=["Prediction"])


@router.post(
    "/predict",
    response_model=PredictionResponse
)
async def predict(request: PredictionRequest):
    try:
        result = await predict_sms(request.text)
        return result

    except AIServiceTimeout as exc:
        raise HTTPException(
            status_code=504,
            detail=str(exc)
        )

    except AIServiceUnavailable as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        )

    except AIServiceInvalidResponse as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    except AIServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )
