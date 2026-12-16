
from pydantic import BaseModel, Field, field_validator


class PredictionRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        description="Isi SMS yang akan diperiksa"
    )

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError("Teks SMS tidak boleh kosong.")

        return value


class PredictionResponse(BaseModel):
    prediction: str = Field(
        ...,
        description="Hasil klasifikasi: spam atau ham"
    )

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="Tingkat keyakinan model dalam rentang 0 sampai 1"
    )
