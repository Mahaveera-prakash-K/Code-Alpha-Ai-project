import logging
from flask import Blueprint, current_app, jsonify, request
from services.translation_service import (
    TranslationService,
    TranslationServiceError,
)
from utils.responses import error_response
from utils.validators import is_valid_language_code, validate_translate_payload

logger = logging.getLogger(__name__)

translation_bp = Blueprint("translation", __name__, url_prefix="/api")


@translation_bp.route("/languages", methods=["GET"])
def list_languages():
    """Retrieve supported languages from Google Cloud Translation API."""
    target = request.args.get("target", "en").strip() or "en"
    if not is_valid_language_code(target, allow_auto=False):
        return error_response(
            f"Invalid target display language code: '{target}'.",
            status_code=400,
        )

    service = TranslationService()
    try:
        languages = service.get_supported_languages(target=target)
    except TranslationServiceError as exc:
        return error_response(exc.message, status_code=exc.status_code)

    return (
        jsonify(
            {
                "success": True,
                "message": "Supported languages retrieved successfully",
                "data": languages,
                "languages": languages,
            }
        ),
        200,
    )


@translation_bp.route("/translate", methods=["POST"])
def translate_text():
    """Translate text using Google Cloud Translation API."""
    if not request.is_json:
        return error_response(
            "Content-Type must be application/json.",
            status_code=400,
        )

    payload = request.get_json(silent=True)
    max_length = current_app.config.get("MAX_TEXT_LENGTH", 5000)
    normalized, validation_error = validate_translate_payload(
        payload, max_text_length=max_length
    )
    if validation_error or normalized is None:
        return error_response(
            validation_error or "Invalid translation request.",
            status_code=400,
        )

    service = TranslationService()
    try:
        result = service.translate(
            text=normalized["text"],
            source_language=normalized["source_language"],
            target_language=normalized["target_language"],
        )
    except TranslationServiceError as exc:
        return error_response(exc.message, status_code=exc.status_code)

    logger.info(
        "Translated %s chars from source=%s to target=%s",
        result["character_count"],
        result["source_language"],
        result["target_language"],
    )

    response_body = {
        "success": True,
        "message": "Translation successful",
        "original_text": result["original_text"],
        "translated_text": result["translated_text"],
        "source_language": result["source_language"],
        "target_language": result["target_language"],
        "data": result,
    }
    if "detected_language" in result:
        response_body["detected_language"] = result["detected_language"]

    return jsonify(response_body), 200
