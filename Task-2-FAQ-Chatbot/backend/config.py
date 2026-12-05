import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Configuration for FAQ Desk Flask backend."""

    APP_NAME: str = "FAQ Desk"
    APP_VERSION: str = "1.0.0"

    FLASK_ENV: str = os.getenv("FLASK_ENV", "development").strip()
    IS_PRODUCTION: bool = FLASK_ENV == "production"
    DEBUG: bool = False if IS_PRODUCTION else os.getenv("FLASK_DEBUG", "1") == "1"
    PORT: int = int(os.getenv("PORT", "5000"))

    _raw_origins: str = os.getenv(
        "CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
    )
    CORS_ORIGINS: list[str] = [
        origin.strip().rstrip("/")
        for origin in _raw_origins.split(",")
        if origin.strip()
    ]

    # Ollama Local AI Configuration
    OLLAMA_BASE_URL: str = os.getenv(
        "OLLAMA_BASE_URL", "http://localhost:11434"
    ).rstrip("/")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b").strip()
    OLLAMA_TIMEOUT: int = int(os.getenv("OLLAMA_TIMEOUT", "120"))

    # FAQ Dataset & Retrieval Configuration
    FAQ_DATASET_PATH: str = os.getenv(
        "FAQ_DATASET_PATH", str(_BASE_DIR / "dataset" / "faqs.json")
    )
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.32"))
    MAX_MESSAGE_LENGTH: int = int(os.getenv("MAX_MESSAGE_LENGTH", "500"))
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_CONTENT_LENGTH", str(64 * 1024)))
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
