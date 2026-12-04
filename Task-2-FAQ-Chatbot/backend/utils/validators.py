from typing import Any, Optional


def validate_chat_payload(
    payload: Any,
    max_length: int = 500,
) -> tuple[Optional[str], Optional[str]]:
    """Validate and normalize a POST /api/chat JSON payload.

    Returns:
        (normalized_message, error_message)
    """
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

    return message, None
