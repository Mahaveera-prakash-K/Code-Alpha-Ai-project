from flask import Blueprint, current_app, jsonify

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint returning structured service and Ollama status."""
    app_name = current_app.config.get("APP_NAME", "FAQ Desk")
    version = current_app.config.get("APP_VERSION", "1.0.0")
    retriever = current_app.extensions.get("chatbot_engine")
    ai_service = current_app.extensions.get("ai_service")

    faq_count = len(retriever.faqs) if retriever is not None else 0
    ai_status = (
        ai_service.check_availability()
        if ai_service is not None
        else {"ollama_reachable": False, "model": None, "model_available": False}
    )

    return (
        jsonify(
            {
                "success": True,
                "application": app_name,
                "status": "ok",
                "version": version,
                "message": f"{app_name} backend running",
                "data": {
                    "application": app_name,
                    "service": app_name,
                    "status": "ok",
                    "version": version,
                    "engine_ready": retriever is not None,
                    "faq_count": faq_count,
                    **ai_status,
                },
            }
        ),
        200,
    )
