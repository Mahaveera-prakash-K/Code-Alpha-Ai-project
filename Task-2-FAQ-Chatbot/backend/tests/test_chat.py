from unittest.mock import MagicMock
from app import create_app
from services.ai_service import AIServiceUnavailableError


def test_chat_endpoint_returns_faq_mode_with_mocked_ai():
    app = create_app()
    mock_ai = MagicMock()
    mock_ai.generate_reply.return_value = {
        "content": "You can contact CodeAlpha support via the email in your onboarding letter.",
        "model": "llama3.2:3b",
        "mode": "faq",
    }
    app.extensions["conversation_service"].ai_service = mock_ai
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        json={"message": "How can I contact support?", "session_id": "test-s1"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["response_mode"] == "faq"
    assert data["matched_faq_id"] == "faq-048"
    assert data["category"] == "Support & Certificates"
    assert data["session_id"] == "test-s1"


def test_chat_endpoint_returns_general_mode_for_general_question():
    app = create_app()
    mock_ai = MagicMock()
    mock_ai.generate_reply.return_value = {
        "content": "Machine learning is a field of AI that learns patterns from data.",
        "model": "llama3.2:3b",
        "mode": "general",
    }
    app.extensions["conversation_service"].ai_service = mock_ai
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        json={"message": "What is machine learning?", "session_id": "test-s2"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["response_mode"] == "general"
    assert data["matched_faq_id"] is None


def test_chat_reset_endpoint_clears_session():
    app = create_app()
    mock_ai = MagicMock()
    mock_ai.generate_reply.return_value = {
        "content": "Answer",
        "model": "llama3.2:3b",
        "mode": "general",
    }
    app.extensions["conversation_service"].ai_service = mock_ai
    client = app.test_client()

    client.post("/api/chat", json={"message": "Hi", "session_id": "reset-me"})
    reset_resp = client.post("/api/chat/reset", json={"session_id": "reset-me"})
    assert reset_resp.status_code == 200
    assert reset_resp.get_json()["cleared"] is True


def test_chat_endpoint_rejects_missing_or_blank_message(client):
    for payload in ({}, {"message": ""}, {"message": "   "}, {"message": 123}):
        resp = client.post("/api/chat", json=payload)
        assert resp.status_code == 400
        assert resp.get_json()["success"] is False


def test_chat_endpoint_rejects_too_long_message(client):
    resp = client.post("/api/chat", json={"message": "a" * 501})
    assert resp.status_code == 400
    assert "maximum length" in resp.get_json()["message"].lower()


def test_chat_endpoint_rejects_unsupported_content_type(client):
    resp = client.post(
        "/api/chat",
        data="How can I contact support?",
        content_type="text/plain",
    )
    assert resp.status_code == 415
    assert resp.get_json()["success"] is False


def test_chat_endpoint_rejects_malformed_json(client):
    resp = client.post(
        "/api/chat",
        data="{bad json",
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_chat_endpoint_handles_ollama_unavailable_safely():
    app = create_app()
    mock_ai = MagicMock()
    mock_ai.generate_reply.side_effect = AIServiceUnavailableError()
    app.extensions["conversation_service"].ai_service = mock_ai
    client = app.test_client()

    resp = client.post("/api/chat", json={"message": "Hello"})
    assert resp.status_code == 503
    assert "ollama" in resp.get_json()["message"].lower()


def test_cors_allows_configured_origin_and_blocks_others(client):
    allowed = client.get("/api/health", headers={"Origin": "http://localhost:5500"})
    assert allowed.headers.get("Access-Control-Allow-Origin") == "http://localhost:5500"

    disallowed = client.get("/api/health", headers={"Origin": "https://evil.example.com"})
    assert disallowed.headers.get("Access-Control-Allow-Origin") is None


def test_chat_endpoint_rejects_invalid_session_id(client):
    resp = client.post(
        "/api/chat",
        json={"message": "Hello", "session_id": "../etc/passwd"},
    )
    assert resp.status_code == 400
    assert "session_id" in resp.get_json()["message"]


def test_chat_endpoint_enforces_rate_limit():
    from utils.rate_limiter import SlidingWindowRateLimiter

    app = create_app()
    mock_ai = MagicMock()
    mock_ai.generate_reply.return_value = {
        "content": "OK",
        "model": "llama3.2:3b",
        "mode": "general",
    }
    app.extensions["conversation_service"].ai_service = mock_ai
    app.extensions["rate_limiter"] = SlidingWindowRateLimiter(
        max_requests=2, window_seconds=60
    )
    client = app.test_client()

    assert client.post("/api/chat", json={"message": "First"}).status_code == 200
    assert client.post("/api/chat", json={"message": "Second"}).status_code == 200
    limited = client.post("/api/chat", json={"message": "Third"})
    assert limited.status_code == 429
    assert limited.get_json()["success"] is False
