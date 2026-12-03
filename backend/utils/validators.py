import re
from typing import Any, Optional

# Matches standard ISO 639-1/2 and BCP-47 language tags (e.g., "en", "ta", "zh-CN", "pt-BR")
_LANGUAGE_CODE_PATTERN = re.compile(r"^[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8})*$")


def is_valid_language_code(code: Any, allow_auto: bool = False) -> bool:
    """Validate that a language code matches standard ISO/BCP-47 format."""
    if not isinstance(code, str):
        return False
    cleaned = code.strip()
    if not cleaned:
        return False
    if allow_auto and cleaned.lower() == "auto":
        return True
    return bool(_LANGUAGE_CODE_PATTERN.match(cleaned))


def validate_translate_payload(
    payload: Any,
    max_text_length: int = 5000,
) -> tuple[Optional[dict[str, str]], Optional[str]]:
    """Validate and normalize a translation request payload.

    Returns:
        (normalized_data, error_message)
    """
    if not isinstance(payload, dict):
        return None, "Request body must be a valid JSON object."

    raw_text = payload.get("text")
    if not isinstance(raw_text, str) or not raw_text.strip():
        return None, "Input text is required and cannot be empty."

    text = raw_text.strip()
    if len(text) > max_text_length:
        return (
            None,
            f"Input text exceeds the maximum limit of {max_text_length} characters.",
        )

    raw_target = payload.get("target_language")
    if not isinstance(raw_target, str) or not raw_target.strip():
        return None, "Target language code is required."

    target_language = raw_target.strip()
    if target_language.lower() == "auto":
        return None, "Target language cannot be 'auto'."
    if not is_valid_language_code(target_language, allow_auto=False):
        return None, f"Invalid target language code: '{target_language}'."

    raw_source = payload.get("source_language", "auto")
    if raw_source is None or (isinstance(raw_source, str) and not raw_source.strip()):
        source_language = "auto"
    elif isinstance(raw_source, str):
        source_language = raw_source.strip()
        if source_language.lower() == "auto":
            source_language = "auto"
        elif not is_valid_language_code(source_language, allow_auto=True):
            return None, f"Invalid source language code: '{source_language}'."
    else:
        return None, "Source language must be a valid string code."

    if (
        source_language != "auto"
        and source_language.lower() == target_language.lower()
    ):
        return None, "Source and target languages must be different."

    return (
        {
            "text": text,
            "source_language": source_language,
            "target_language": target_language,
        },
        None,
    )
