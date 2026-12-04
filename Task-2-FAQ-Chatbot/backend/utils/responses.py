from typing import Any, Optional
from flask import Response, jsonify


def success_response(
    data: Any = None,
    message: str = "Success",
    status_code: int = 200,
) -> tuple[Response, int]:
    """Return a standardized JSON success response."""
    return (
        jsonify(
            {
                "success": True,
                "message": message,
                "data": data,
            }
        ),
        status_code,
    )


def error_response(
    message: str = "An error occurred",
    status_code: int = 400,
    details: Optional[Any] = None,
) -> tuple[Response, int]:
    """Return a standardized JSON error response."""
    payload: dict[str, Any] = {
        "success": False,
        "message": message,
    }
    if details is not None:
        payload["details"] = details
    return jsonify(payload), status_code
