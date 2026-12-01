from flask import Blueprint
from services.translation_service import TranslationService
from utils.responses import success_response

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint verifying backend and configuration status."""
    translation_service = TranslationService()
    return success_response(
        data={
            "status": "ok",
            "service": "LinguaAI Backend",
            "version": "0.1.0",
            "translation_api_configured": translation_service.is_configured(),
        },
        message="LinguaAI backend is running",
    )
