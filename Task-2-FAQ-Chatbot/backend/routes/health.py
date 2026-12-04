from flask import Blueprint
from utils.responses import success_response

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for Task 2 FAQ Chatbot backend."""
    return success_response(
        data={
            "status": "ok",
            "service": "FAQ Chatbot Backend",
            "version": "0.1.0",
        },
        message="FAQ Chatbot backend running",
    )
