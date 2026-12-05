import re
from typing import Any, Optional

_SESSION_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,100}$")


def validate_session_id(raw_session_id: Any) -> tuple[Optional[str], Optional[str]]:
    """Validate an optional session_id string."""
    if raw_session_id is None:
        return None, None
    if not isinstance(raw_session_id, str):
        return None, "Field 'session_id' must be a string."
    cleaned = raw_session_id.strip()
    if not cleaned:
        return None, None
    if not _SESSION_ID_PATTERN.match(cleaned):
        return (
            None,
            "Field 'session_id' must be 1-100 alphanumeric, hyphen, or underscore characters.",
        )
    return cleaned, None


def validate_chat_payload(
    payload: Any,
    max_length: int = 500,
) -> tuple[Optional[dict[str, Optional[str]]], Optional[str]]:
    """Validate and normalize a POST /api/chat JSON payload."""
    if not isinstance(payload, dict):
        return None, "Request body must be a valid JSON object."

    raw_message = payload.get("message")
    if not isinstance(raw_message, str) or not raw_message.strip():
        return None, "Field 'message' is required and cannot be blank."

    message = raw_message.strip()
    if len(message) > max_length:
        return (
            None,
            f"Message exceeds the maximum length of {max_length} characters.",
        )

    session_id, sid_error = validate_session_id(payload.get("session_id"))
    if sid_error:
        return None, sid_error

    return {"message": message, "session_id": session_id}, None
