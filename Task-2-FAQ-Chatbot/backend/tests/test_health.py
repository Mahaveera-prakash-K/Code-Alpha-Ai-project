def test_health_endpoint_returns_200(client):
    """Verify GET /api/health returns 200 OK with application, status, and version."""
    response = client.get("/api/health")
    assert response.status_code == 200

    payload = response.get_json()
    assert payload["success"] is True
    assert payload["application"] == "FAQ Desk"
    assert payload["status"] == "ok"
    assert payload["version"] == "1.0.0"
    assert payload["data"]["engine_ready"] is True
    assert payload["data"]["faq_count"] >= 50


def test_unknown_route_returns_404_json(client):
    """Verify unknown routes return structured JSON 404."""
    response = client.get("/api/nonexistent")
    assert response.status_code == 404
    payload = response.get_json()
    assert payload["success"] is False
