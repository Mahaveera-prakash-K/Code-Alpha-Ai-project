import logging
from flask import Blueprint, current_app, jsonify, request
from services.ai_service import AIServiceError
from utils.responses import error_response
from utils.validators import validate_chat_payload, validate_session_id

logger = logging.getLogger(__name__)

chat_bp = Blueprint("chat", __name__, url_prefix="/api")


@chat_bp.route("/chat", methods=["POST"])
def chat():
    """Process a user message in FAQ mode or General AI mode."""
    limiter = current_app.extensions.get("rate_limiter")
    client_key = request.remote_addr or "local"
    if limiter is not None and not limiter.is_allowed(client_key):
        return error_response(
            "Rate limit exceeded. Please wait a moment before sending another message.",
            status_code=429,
        )

    if not request.is_json:
        return error_response(
            "Unsupported Media Type. Content-Type must be application/json.",
            status_code=415,
        )

    payload = request.get_json(silent=True)
    if payload is None:
        return error_response("Malformed JSON request body.", status_code=400)

    max_length = current_app.config.get("MAX_MESSAGE_LENGTH", 500)
    normalized, validation_error = validate_chat_payload(payload, max_length=max_length)
    if validation_error or normalized is None:
        return error_response(
            validation_error or "Invalid chat request.",
            status_code=400,
        )

    conversation_service = current_app.extensions.get("conversation_service")
    if conversation_service is None:
        logger.error("ConversationService is not initialized in app.extensions")
        return error_response("Chat service is unavailable.", status_code=503)

    try:
        result = conversation_service.handle_message(
            message=normalized["message"],
            session_id=normalized["session_id"],
        )
    except AIServiceError as exc:
        return error_response(exc.message, status_code=exc.status_code)
    except Exception:
        logger.exception("Unexpected error during chat processing")
        return error_response(
            "Unable to process your question right now.",
            status_code=500,
        )

    return jsonify(result), 200


@chat_bp.route("/chat/reset", methods=["POST"])
def reset_chat():
    """Reset conversation history for a single session."""
    if not request.is_json:
        return error_response(
            "Unsupported Media Type. Content-Type must be application/json.",
            status_code=415,
        )

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return error_response("Request body must be a valid JSON object.", status_code=400)

    session_id, sid_error = validate_session_id(payload.get("session_id"))
    if sid_error:
        return error_response(sid_error, status_code=400)

    conversation_service = current_app.extensions.get("conversation_service")
    if conversation_service is None:
        return error_response("Chat service is unavailable.", status_code=503)

    result = conversation_service.reset_session(session_id)
    return jsonify(result), 200
