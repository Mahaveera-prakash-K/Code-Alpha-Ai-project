"""Route blueprints for Task 2 FAQ Chatbot backend."""

from routes.chat import chat_bp
from routes.health import health_bp

__all__ = ["chat_bp", "health_bp"]
