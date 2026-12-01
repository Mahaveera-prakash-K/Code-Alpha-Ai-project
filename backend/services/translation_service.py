from typing import Optional
from config import Config


class TranslationService:
    """Service wrapper for Google Cloud Translation API integration."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else Config.GOOGLE_TRANSLATE_API_KEY
        self.api_url = api_url if api_url is not None else Config.GOOGLE_TRANSLATE_API_URL

    def is_configured(self) -> bool:
        """Return True if a non-placeholder Google Translate API key is configured."""
        return bool(
            self.api_key
            and self.api_key != "your_google_cloud_translation_api_key_here"
        )
