from flask import Blueprint
from services.translation_service import TranslationService
from utils.responses import success_response

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint verifying backend and Ollama status."""
    translation_service = TranslationService()
    ollama_status = translation_service.check_health()
    return success_response(
        data={
            "status": "ok",
            "service": "LinguaAI Backend",
            "version": "0.2.0",
            "provider": "ollama",
            **ollama_status,
        },
        message="LinguaAI backend running",
    )
