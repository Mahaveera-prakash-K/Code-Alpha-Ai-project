from unittest.mock import Mock, patch
import requests
from app import create_app


@patch("services.translation_service.requests.get")
def test_health_endpoint(mock_get):
    """Verify /api/health returns 200 OK with Ollama model status."""
    mock_resp = Mock(spec=requests.Response)
    mock_resp.ok = True
    mock_resp.json.return_value = {
        "models": [{"name": "llama3.2:3b"}]
    }
    mock_get.return_value = mock_resp

    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")
    assert response.status_code == 200

    payload = response.get_json()
    assert payload["success"] is True
    assert payload["data"]["status"] == "ok"
    assert payload["data"]["service"] == "LinguaAI Backend"
    assert payload["data"]["provider"] == "ollama"
    assert payload["data"]["model"] == "llama3.2:3b"
    assert payload["data"]["ollama_reachable"] is True
    assert payload["data"]["model_available"] is True
