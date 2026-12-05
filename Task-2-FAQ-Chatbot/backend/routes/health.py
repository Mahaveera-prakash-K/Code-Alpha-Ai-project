from flask import Blueprint, current_app, jsonify

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint returning structured service metadata."""
    app_name = current_app.config.get("APP_NAME", "FAQ Desk")
    version = current_app.config.get("APP_VERSION", "1.0.0")
    engine = current_app.extensions.get("chatbot_engine")
    faq_count = len(engine.faqs) if engine is not None else 0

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
                    "engine_ready": engine is not None,
                    "faq_count": faq_count,
                },
            }
        ),
        200,
    )
