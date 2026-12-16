
import os
from dotenv import load_dotenv

# Memuat konfigurasi dari file .env jika tersedia
load_dotenv()

# Alamat AI Model Service
AI_SERVICE_URL = os.getenv(
    "AI_SERVICE_URL",
    "http://localhost:8001"
).rstrip("/")

# Batas waktu komunikasi dengan AI Service (detik)
AI_SERVICE_TIMEOUT = float(
    os.getenv("AI_SERVICE_TIMEOUT", "10")
)
