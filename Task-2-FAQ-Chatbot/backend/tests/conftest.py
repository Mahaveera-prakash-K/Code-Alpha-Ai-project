import pytest
from app import create_app


@pytest.fixture
def app():
    """Create a Flask application instance configured for testing."""
    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()
