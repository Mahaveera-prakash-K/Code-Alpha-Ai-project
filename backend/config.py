import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    FLASK_ENV: str = os.getenv("FLASK_ENV", "development").strip()
    IS_PRODUCTION: bool = FLASK_ENV == "production"
    DEBUG: bool = (
        False if IS_PRODUCTION else os.getenv("FLASK_DEBUG", "1") == "1"
    )
    PORT: int = int(os.getenv("PORT", "5000"))

    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173").strip()
    _default_origins: str = (
        FRONTEND_URL
        if IS_PRODUCTION
        else f"{FRONTEND_URL},http://127.0.0.1:5173"
    )
    _raw_origins: str = os.getenv("CORS_ORIGINS", _default_origins)
    CORS_ORIGINS: list[str] = list(
        dict.fromkeys(
            origin.strip().rstrip("/")
            for origin in _raw_origins.split(",")
            if origin.strip()
        )
    )

    GOOGLE_TRANSLATE_API_KEY: str = os.getenv("GOOGLE_TRANSLATE_API_KEY", "").strip()
    GOOGLE_TRANSLATE_API_URL: str = os.getenv(
        "GOOGLE_TRANSLATE_API_URL",
        "https://translation.googleapis.com/language/translate/v2",
    ).rstrip("/")

    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "10"))
    MAX_TEXT_LENGTH: int = int(os.getenv("MAX_TEXT_LENGTH", "5000"))
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_CONTENT_LENGTH", str(64 * 1024)))
