import logging
from typing import Any, Optional
import requests
from flask import current_app, has_app_context
from config import Config

logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES: list[dict[str, str]] = [
    {"code": "en", "name": "English"},
    {"code": "ta", "name": "Tamil"},
    {"code": "hi", "name": "Hindi"},
    {"code": "es", "name": "Spanish"},
    {"code": "fr", "name": "French"},
    {"code": "de", "name": "German"},
    {"code": "it", "name": "Italian"},
    {"code": "pt", "name": "Portuguese"},
    {"code": "nl", "name": "Dutch"},
    {"code": "ru", "name": "Russian"},
    {"code": "zh-CN", "name": "Chinese (Simplified)"},
    {"code": "zh-TW", "name": "Chinese (Traditional)"},
    {"code": "ja", "name": "Japanese"},
    {"code": "ko", "name": "Korean"},
    {"code": "ar", "name": "Arabic"},
    {"code": "bn", "name": "Bengali"},
    {"code": "te", "name": "Telugu"},
    {"code": "mr", "name": "Marathi"},
    {"code": "ur", "name": "Urdu"},
    {"code": "tr", "name": "Turkish"},
    {"code": "vi", "name": "Vietnamese"},
    {"code": "th", "name": "Thai"},
    {"code": "id", "name": "Indonesian"},
    {"code": "pl", "name": "Polish"},
    {"code": "uk", "name": "Ukrainian"},
    {"code": "el", "name": "Greek"},
    {"code": "sv", "name": "Swedish"},
    {"code": "no", "name": "Norwegian"},
    {"code": "da", "name": "Danish"},
    {"code": "fi", "name": "Finnish"},
    {"code": "cs", "name": "Czech"},
    {"code": "ro", "name": "Romanian"},
    {"code": "hu", "name": "Hungarian"},
    {"code": "he", "name": "Hebrew"},
]

_LANGUAGE_MAP: dict[str, str] = {
    item["code"].lower(): item["name"] for item in SUPPORTED_LANGUAGES
}


class TranslationServiceError(Exception):
    """Base exception for translation service failures."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ModelNotFoundError(TranslationServiceError):
    """Raised when the configured Ollama model is not installed."""

    def __init__(self, model: str) -> None:
        super().__init__(
            f"Ollama model '{model}' is not available. Run 'ollama pull {model}' and try again.",
            status_code=503,
        )


class UpstreamNetworkError(TranslationServiceError):
    """Raised when network communication with Ollama fails."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message, status_code=status_code)


class TranslationService:
    """Service wrapper for local/hosted Ollama chat-based translation."""

    def __init__(
        self,
        ollama_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
    ) -> None:
        cfg = current_app.config if has_app_context() else {}
        self.ollama_url = (
            ollama_url
            if ollama_url is not None
            else cfg.get("OLLAMA_URL", Config.OLLAMA_URL)
        ).rstrip("/")
        self.model = (
            model if model is not None else cfg.get("OLLAMA_MODEL", Config.OLLAMA_MODEL)
        ).strip()
        self.timeout = (
            timeout
            if timeout is not None
            else cfg.get("REQUEST_TIMEOUT", Config.REQUEST_TIMEOUT)
        )

    @staticmethod
    def resolve_language_name(code: str) -> str:
        """Resolve an ISO/BCP-47 language code to a human-readable language name."""
        if not code or code.lower() == "auto":
            return "auto"
        return _LANGUAGE_MAP.get(code.lower(), code)

    def check_health(self) -> dict[str, Any]:
        """Check whether Ollama is reachable and the configured model is installed."""
        reachable = False
        model_available = False
        try:
            resp = requests.get(f"{self.ollama_url}/api/tags", timeout=3)
            if resp.ok:
                reachable = True
                data = resp.json()
                models = data.get("models", [])
                names = {
                    m.get("name", "") for m in models if isinstance(m, dict)
                }
                model_available = any(
                    name == self.model or name.startswith(f"{self.model}:")
                    for name in names
                )
        except requests.RequestException:
            reachable = False
            model_available = False

        return {
            "ollama_url": self.ollama_url,
            "model": self.model,
            "ollama_reachable": reachable,
            "model_available": model_available,
        }

    def get_supported_languages(self) -> list[dict[str, str]]:
        """Return supported languages for multilingual translation."""
        return list(SUPPORTED_LANGUAGES)

    def _build_messages(
        self, text: str, source_language: str, target_language: str
    ) -> list[dict[str, str]]:
        target_name = self.resolve_language_name(target_language)

        if source_language.lower() == "auto":
            system_prompt = (
                "You are a professional multilingual translator. "
                f"Automatically detect the source language of the user's text and translate it accurately into {target_name}. "
                "Preserve the original meaning, tone, formatting, line breaks, proper names, numbers, and punctuation. "
                "Return ONLY the translated text with no explanations, no quotes, and no extra commentary."
            )
        else:
            source_name = self.resolve_language_name(source_language)
            system_prompt = (
                "You are a professional multilingual translator. "
                f"Translate the user's text from {source_name} into {target_name}. "
                "Preserve the original meaning, tone, formatting, line breaks, proper names, numbers, and punctuation. "
                "Return ONLY the translated text with no explanations, no quotes, and no extra commentary."
            )

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ]

    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> dict[str, Any]:
        """Translate text using Ollama /api/chat with streaming disabled."""
        endpoint = f"{self.ollama_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": self._build_messages(text, source_language, target_language),
            "stream": False,
            "options": {
                "temperature": 0.1,
            },
        }

        try:
            response = requests.post(
                endpoint,
                json=payload,
                timeout=self.timeout,
            )
        except requests.Timeout as exc:
            logger.error("Ollama request timed out after %ss", self.timeout)
            raise UpstreamNetworkError(
                "Translation request timed out. Please try again.",
                status_code=504,
            ) from exc
        except requests.RequestException as exc:
            logger.error("Unable to connect to Ollama at %s: %s", self.ollama_url, type(exc).__name__)
            raise UpstreamNetworkError(
                "Unable to connect to local Ollama service. Ensure Ollama is running on http://localhost:11434.",
                status_code=503,
            ) from exc

        if response.status_code == 404:
            raise ModelNotFoundError(self.model)

        if not response.ok:
            error_detail = ""
            try:
                err_json = response.json()
                if isinstance(err_json, dict):
                    error_detail = str(err_json.get("error", ""))
            except ValueError:
                error_detail = ""

            if "not found" in error_detail.lower() and "model" in error_detail.lower():
                raise ModelNotFoundError(self.model)

            logger.warning(
                "Ollama returned error status=%s detail=%s",
                response.status_code,
                error_detail or "unknown",
            )
            raise TranslationServiceError(
                error_detail or "Ollama encountered an error while translating.",
                status_code=502,
            )

        try:
            body = response.json()
            translated_text = body["message"]["content"].strip()
        except (ValueError, KeyError, TypeError) as exc:
            logger.error("Unexpected response format from Ollama /api/chat")
            raise TranslationServiceError(
                "Received malformed response from Ollama.",
                status_code=502,
            ) from exc

        if not translated_text:
            raise TranslationServiceError(
                "Ollama returned an empty translation.",
                status_code=502,
            )

        return {
            "original_text": text,
            "translated_text": translated_text,
            "source_language": source_language,
            "target_language": target_language,
            "model": self.model,
            "character_count": len(text),
        }
