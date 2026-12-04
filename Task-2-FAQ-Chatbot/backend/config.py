import os
from dotenv import load_dotenv

load_dotenv()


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
