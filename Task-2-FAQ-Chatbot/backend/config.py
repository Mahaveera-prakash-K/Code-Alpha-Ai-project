import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Configuration for Task 2 FAQ Chatbot Flask backend."""

    FLASK_ENV: str = os.getenv("FLASK_ENV", "development").strip()
    DEBUG: bool = (
        False if FLASK_ENV == "production" else os.getenv("FLASK_DEBUG", "1") == "1"
    )
    PORT: int = int(os.getenv("PORT", "5001"))

    _raw_origins: str = os.getenv(
        "CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
    )
    CORS_ORIGINS: list[str] = [
        origin.strip().rstrip("/")
        for origin in _raw_origins.split(",")
        if origin.strip()
    ]

    FAQ_DATASET_PATH: str = os.getenv(
        "FAQ_DATASET_PATH", str(_BASE_DIR / "dataset" / "faqs.json")
    )
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.32"))
    MAX_MESSAGE_LENGTH: int = int(os.getenv("MAX_MESSAGE_LENGTH", "500"))
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_CONTENT_LENGTH", str(64 * 1024)))
