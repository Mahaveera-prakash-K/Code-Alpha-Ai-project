from unittest.mock import MagicMock
from app import create_app


def test_chat_endpoint_returns_matched_faq():
    app = create_app()
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        json={"message": "How can I contact support?"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["fallback"] is False
    assert data["matched"] is True
    assert data["faq_id"] == "faq-048"
    assert data["category"] == "Support & Certificates"
    assert isinstance(data["similarity_score"], float)
    assert data["similarity_score"] >= 0.32
    assert "support" in data["answer"].lower()


def test_chat_endpoint_returns_fallback_for_unrelated_message():
    app = create_app()
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        json={"message": "Tell me about quantum computing superconductors"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["fallback"] is True
    assert data["matched"] is False
    assert "faq_id" not in data
    assert "category" not in data


def test_chat_endpoint_rejects_missing_or_blank_message():
    app = create_app()
    client = app.test_client()

    for payload in ({}, {"message": ""}, {"message": "   "}, {"message": 123}):
        resp = client.post("/api/chat", json=payload)
        assert resp.status_code == 400
        assert resp.get_json()["success"] is False


def test_chat_endpoint_rejects_too_long_message():
    app = create_app()
    client = app.test_client()

    resp = client.post("/api/chat", json={"message": "a" * 501})
    assert resp.status_code == 400
    assert "maximum length" in resp.get_json()["message"].lower()


def test_chat_endpoint_rejects_unsupported_content_type():
    app = create_app()
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        data="How can I contact support?",
        content_type="text/plain",
    )
    assert resp.status_code == 415
    assert resp.get_json()["success"] is False


def test_chat_endpoint_rejects_malformed_json():
    app = create_app()
    client = app.test_client()

    resp = client.post(
        "/api/chat",
        data="{bad json",
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_chat_endpoint_handles_engine_error_safely():
    app = create_app()
    broken_engine = MagicMock()
    broken_engine.match.side_effect = RuntimeError("internal vector error")
    app.extensions["chatbot_engine"] = broken_engine

    client = app.test_client()
    resp = client.post("/api/chat", json={"message": "Hello"})

    assert resp.status_code == 500
    body = resp.get_json()
    assert body["success"] is False
    assert "internal vector error" not in resp.get_data(as_text=True)


def test_cors_allows_configured_origin_and_blocks_others():
    app = create_app()
    client = app.test_client()

    allowed = client.get("/api/health", headers={"Origin": "http://localhost:5500"})
    assert allowed.headers.get("Access-Control-Allow-Origin") == "http://localhost:5500"

    disallowed = client.get("/api/health", headers={"Origin": "https://evil.example.com"})
    assert disallowed.headers.get("Access-Control-Allow-Origin") is None
