import logging
from flask import Blueprint, current_app, jsonify, request
from utils.responses import error_response
from utils.validators import validate_chat_payload

logger = logging.getLogger(__name__)

chat_bp = Blueprint("chat", __name__, url_prefix="/api")


@chat_bp.route("/chat", methods=["POST"])
def chat():
    """Match a user message against the FAQ knowledge base."""
    if not request.is_json:
        return error_response(
            "Unsupported Media Type. Content-Type must be application/json.",
            status_code=415,
        )

    payload = request.get_json(silent=True)
    if payload is None:
        return error_response("Malformed JSON request body.", status_code=400)

    max_length = current_app.config.get("MAX_MESSAGE_LENGTH", 500)
    message, validation_error = validate_chat_payload(payload, max_length=max_length)
    if validation_error or message is None:
        return error_response(
            validation_error or "Invalid chat request.",
            status_code=400,
        )

    engine = current_app.extensions.get("chatbot_engine")
    if engine is None:
        logger.error("FAQChatbotEngine is not initialized in app.extensions")
        return error_response(
            "Chatbot matching engine is unavailable.",
            status_code=503,
        )

    try:
        result = engine.match(message)
    except Exception:
        logger.exception("Unexpected error during FAQ matching")
        return error_response(
            "Unable to process your question right now.",
            status_code=500,
        )

    response_body: dict = {
        "success": True,
        "answer": result["answer"],
        "fallback": not result["matched"],
        "matched": result["matched"],
        "top_matches": result.get("top_matches", []),
    }

    if result["matched"]:
        response_body["category"] = result["category"]
        response_body["faq_id"] = result["faq_id"]
        response_body["matched_question"] = result["matched_question"]
        response_body["similarity_score"] = result["similarity_score"]

    return jsonify(response_body), 200
