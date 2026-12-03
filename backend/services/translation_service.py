import html
import logging
from typing import Any, Optional
import requests
from flask import current_app, has_app_context
from config import Config

logger = logging.getLogger(__name__)


class TranslationServiceError(Exception):
    """Base exception for translation service failures."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ConfigurationError(TranslationServiceError):
    """Raised when the translation API key is missing or unconfigured."""

    def __init__(self, message: str = "Google Translation API key is not configured.") -> None:
        super().__init__(message, status_code=503)


class AuthenticationError(TranslationServiceError):
    """Raised when Google Cloud Translation API rejects credentials."""

    def __init__(self, message: str = "Translation API authentication failed. Check your API key.") -> None:
        super().__init__(message, status_code=401)


class QuotaExceededError(TranslationServiceError):
    """Raised when Google Cloud Translation API quota or rate limit is exceeded."""

    def __init__(self, message: str = "Translation API quota exceeded. Please try again later.") -> None:
        super().__init__(message, status_code=429)


class UnsupportedLanguageError(TranslationServiceError):
    """Raised when the translation provider rejects a language or pair."""

    def __init__(self, message: str = "Unsupported language or language pair.") -> None:
        super().__init__(message, status_code=400)


class UpstreamNetworkError(TranslationServiceError):
    """Raised when network communication with Google Translation API fails."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message, status_code=status_code)


class TranslationService:
    """Service wrapper for Google Cloud Translation API v2."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
        timeout: Optional[int] = None,
    ) -> None:
        cfg = current_app.config if has_app_context() else {}
        self.api_key = (
            api_key
            if api_key is not None
            else cfg.get("GOOGLE_TRANSLATE_API_KEY", Config.GOOGLE_TRANSLATE_API_KEY)
        )
        self.api_url = (
            api_url
            if api_url is not None
            else cfg.get("GOOGLE_TRANSLATE_API_URL", Config.GOOGLE_TRANSLATE_API_URL)
        ).rstrip("/")
        self.timeout = (
            timeout
            if timeout is not None
            else cfg.get("REQUEST_TIMEOUT", Config.REQUEST_TIMEOUT)
        )

    def is_configured(self) -> bool:
        """Return True if a non-placeholder Google Translate API key is configured."""
        return bool(
            self.api_key
            and self.api_key != "your_google_cloud_translation_api_key_here"
        )

    def _require_api_key(self) -> None:
        if not self.is_configured():
            logger.error("Translation attempted without configured GOOGLE_TRANSLATE_API_KEY")
            raise ConfigurationError()

    def _handle_google_error(self, response: requests.Response) -> None:
        """Map Google Cloud Translation API error responses to domain exceptions."""
        status = response.status_code
        provider_message = ""
        try:
            err_json = response.json()
            provider_message = (
                err_json.get("error", {}).get("message", "")
                if isinstance(err_json, dict)
                else ""
            )
        except ValueError:
            provider_message = ""

        logger.warning(
            "Google Translation API returned error status=%s message=%s",
            status,
            provider_message or "unknown",
        )

        if status in (401, 403):
            if "quota" in provider_message.lower() or "limit" in provider_message.lower():
                raise QuotaExceededError()
            raise AuthenticationError()
        if status == 429:
            raise QuotaExceededError()
        if status == 400:
            detail = (
                provider_message
                if provider_message
                else "Unsupported language or invalid translation request."
            )
            raise UnsupportedLanguageError(detail)

        raise TranslationServiceError(
            "Translation provider encountered an unexpected error.",
            status_code=502,
        )

    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> dict[str, Any]:
        """Translate text using Google Cloud Translation API v2."""
        self._require_api_key()

        body: dict[str, Any] = {
            "q": text,
            "target": target_language,
            "format": "text",
        }
        if source_language and source_language.lower() != "auto":
            body["source"] = source_language

        try:
            response = requests.post(
                self.api_url,
                params={"key": self.api_key},
                json=body,
                timeout=self.timeout,
            )
        except requests.Timeout as exc:
            logger.error("Google Translation API request timed out after %ss", self.timeout)
            raise UpstreamNetworkError(
                "Translation request timed out. Please try again.",
                status_code=504,
            ) from exc
        except requests.RequestException as exc:
            logger.error("Network error calling Google Translation API: %s", type(exc).__name__)
            raise UpstreamNetworkError(
                "Unable to reach the translation service due to a network error.",
                status_code=502,
            ) from exc

        if not response.ok:
            self._handle_google_error(response)

        try:
            payload = response.json()
            translations = payload["data"]["translations"]
            first = translations[0]
            translated_text = html.unescape(first["translatedText"])
            detected = first.get("detectedSourceLanguage")
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            logger.error("Unexpected response format from Google Translation API")
            raise TranslationServiceError(
                "Received malformed response from translation provider.",
                status_code=502,
            ) from exc

        effective_source = (
            detected if source_language == "auto" and detected else source_language
        )

        result: dict[str, Any] = {
            "original_text": text,
            "translated_text": translated_text,
            "source_language": effective_source,
            "target_language": target_language,
            "character_count": len(text),
        }
        if detected:
            result["detected_language"] = detected

        return result

    def get_supported_languages(self, target: str = "en") -> list[dict[str, str]]:
        """Retrieve supported languages from Google Cloud Translation API."""
        self._require_api_key()

        try:
            response = requests.get(
                f"{self.api_url}/languages",
                params={"key": self.api_key, "target": target},
                timeout=self.timeout,
            )
        except requests.Timeout as exc:
            logger.error("Google Languages API request timed out after %ss", self.timeout)
            raise UpstreamNetworkError(
                "Language list request timed out. Please try again.",
                status_code=504,
            ) from exc
        except requests.RequestException as exc:
            logger.error("Network error calling Google Languages API: %s", type(exc).__name__)
            raise UpstreamNetworkError(
                "Unable to reach the translation service due to a network error.",
                status_code=502,
            ) from exc

        if not response.ok:
            self._handle_google_error(response)

        try:
            payload = response.json()
            raw_languages = payload["data"]["languages"]
            return [
                {
                    "code": item["language"],
                    "name": item.get("name", item["language"]),
                }
                for item in raw_languages
                if isinstance(item, dict) and "language" in item
            ]
        except (ValueError, KeyError, TypeError) as exc:
            logger.error("Unexpected language list format from Google Translation API")
            raise TranslationServiceError(
                "Received malformed language list from translation provider.",
                status_code=502,
            ) from exc
