from app import create_app


def test_health_endpoint_returns_200():
    """Verify GET /api/health returns 200 OK with service metadata."""
    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")
    assert response.status_code == 200

    payload = response.get_json()
    assert payload["success"] is True
    assert payload["message"] == "FAQ Chatbot backend running"
    assert payload["data"]["status"] == "ok"
    assert payload["data"]["service"] == "FAQ Chatbot Backend"
    assert payload["data"]["version"] == "0.2.0"
    assert payload["data"]["engine_ready"] is True
    assert payload["data"]["faq_count"] >= 50


def test_unknown_route_returns_404_json():
    """Verify unknown routes return structured JSON 404."""
    app = create_app()
    client = app.test_client()

    response = client.get("/api/nonexistent")
    assert response.status_code == 404
    payload = response.get_json()
    assert payload["success"] is False
