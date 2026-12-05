import logging
from flask import Flask
from flask_cors import CORS
from config import Config
from nlp.chatbot_engine import FAQChatbotEngine
from routes import chat_bp, health_bp
from services.ai_service import AIService
from services.conversation_service import ConversationService
from utils.rate_limiter import SlidingWindowRateLimiter
from utils.responses import error_response


def configure_logging(app: Flask) -> None:
    """Configure application logging without leaking secrets."""
    level = logging.DEBUG if app.config.get("DEBUG") else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def create_app(config_class: type[Config] = Config) -> Flask:
    """Application factory for FAQ Desk Flask backend."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    configure_logging(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    retriever = FAQChatbotEngine(
        dataset_path=app.config.get("FAQ_DATASET_PATH"),
        similarity_threshold=app.config.get("SIMILARITY_THRESHOLD"),
    )
    ai_service = AIService(
        base_url=app.config.get("OLLAMA_BASE_URL"),
        model=app.config.get("OLLAMA_MODEL"),
        timeout=app.config.get("OLLAMA_TIMEOUT"),
    )
    conversation_service = ConversationService(
        retriever=retriever,
        ai_service=ai_service,
    )

    app.extensions["chatbot_engine"] = retriever
    app.extensions["ai_service"] = ai_service
    app.extensions["conversation_service"] = conversation_service
    app.extensions["rate_limiter"] = SlidingWindowRateLimiter(
        max_requests=app.config.get("RATE_LIMIT_PER_MINUTE", 60),
        window_seconds=60,
    )

    app.register_blueprint(health_bp)
    app.register_blueprint(chat_bp)

    @app.errorhandler(400)
    def bad_request(_error):
        return error_response("Bad request", status_code=400)

    @app.errorhandler(404)
    def not_found(_error):
        return error_response("Resource not found", status_code=404)

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return error_response("Method not allowed", status_code=405)

    @app.errorhandler(413)
    def payload_too_large(_error):
        return error_response("Request payload is too large", status_code=413)

    @app.errorhandler(415)
    def unsupported_media_type(_error):
        return error_response("Unsupported media type", status_code=415)

    @app.errorhandler(500)
    def internal_error(_error):
        return error_response("Internal server error", status_code=500)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=app.config["PORT"],
        debug=app.config["DEBUG"],
    )
