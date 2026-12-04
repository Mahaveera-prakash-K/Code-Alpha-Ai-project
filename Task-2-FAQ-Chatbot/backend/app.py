from flask import Flask
from flask_cors import CORS
from config import Config
from routes import health_bp
from utils.responses import error_response


def create_app(config_class: type[Config] = Config) -> Flask:
    """Application factory for Task 2 FAQ Chatbot Flask backend."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    app.register_blueprint(health_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return error_response("Resource not found", status_code=404)

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return error_response("Method not allowed", status_code=405)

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
