from flask import Blueprint, current_app
from utils.responses import success_response

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for Task 2 FAQ Chatbot backend."""
    engine = current_app.extensions.get("chatbot_engine")
    faq_count = len(engine.faqs) if engine is not None else 0

    return success_response(
        data={
            "status": "ok",
            "service": "FAQ Chatbot Backend",
            "version": "0.2.0",
            "engine_ready": engine is not None,
            "faq_count": faq_count,
        },
        message="FAQ Chatbot backend running",
    )
