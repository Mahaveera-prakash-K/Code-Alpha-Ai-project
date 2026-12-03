"""Route blueprints for the LinguaAI backend."""

from routes.health import health_bp
from routes.translation import translation_bp

__all__ = ["health_bp", "translation_bp"]
