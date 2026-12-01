from app import create_app


def test_health_endpoint():
    """Verify /api/health returns 200 OK with expected service metadata."""
    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")
    assert response.status_code == 200

    payload = response.get_json()
    assert payload["success"] is True
    assert payload["data"]["status"] == "ok"
    assert payload["data"]["service"] == "LinguaAI Backend"
    assert "translation_api_configured" in payload["data"]
