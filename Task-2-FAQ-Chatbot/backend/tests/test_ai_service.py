from unittest.mock import Mock, patch
import pytest
import requests
from services.ai_service import (
    AIModelNotFoundError,
    AIService,
    AIServiceError,
    AIServiceUnavailableError,
    AITimeoutError,
)


def _mock_resp(status_code: int, json_body=None):
    resp = Mock(spec=requests.Response)
    resp.status_code = status_code
    resp.ok = 200 <= status_code < 300
    if isinstance(json_body, Exception):
        resp.json.side_effect = json_body
    else:
        resp.json.return_value = json_body
    return resp


@patch("services.ai_service.requests.get")
def test_check_availability_detects_model(mock_get):
    mock_get.return_value = _mock_resp(
        200, {"models": [{"name": "llama3.2:3b"}]}
    )
    service = AIService(base_url="http://localhost:11434", model="llama3.2:3b")
    status = service.check_availability()
    assert status["ollama_reachable"] is True
    assert status["model_available"] is True


@patch("services.ai_service.requests.post")
def test_generate_reply_faq_mode_grounds_in_retrieved_faq(mock_post):
    mock_post.return_value = _mock_resp(
        200,
        {"message": {"role": "assistant", "content": "The internship runs for four weeks."}},
    )
    service = AIService(base_url="http://localhost:11434", model="llama3.2:3b", timeout=30)
    result = service.generate_reply(
        conversation_messages=[{"role": "user", "content": "How long is it?"}],
        mode="faq",
        retrieved_faq={
            "faq_id": "faq-002",
            "category": "Internship & Program",
            "matched_question": "How long does the CodeAlpha internship last?",
            "answer": "The standard CodeAlpha internship cohort runs for four weeks.",
        },
    )
    assert result["content"] == "The internship runs for four weeks."
    assert result["mode"] == "faq"

    sent_payload = mock_post.call_args[1]["json"]
    assert sent_payload["stream"] is False
    assert sent_payload["model"] == "llama3.2:3b"
    assert "faq-002" in sent_payload["messages"][0]["content"]


@patch("services.ai_service.requests.post")
def test_generate_reply_handles_unavailable_server(mock_post):
    mock_post.side_effect = requests.ConnectionError("refused")
    service = AIService()
    with pytest.raises(AIServiceUnavailableError):
        service.generate_reply([{"role": "user", "content": "Hi"}])


@patch("services.ai_service.requests.post")
def test_generate_reply_handles_missing_model(mock_post):
    mock_post.return_value = _mock_resp(404, {"error": "model 'llama3.2:3b' not found"})
    service = AIService()
    with pytest.raises(AIModelNotFoundError):
        service.generate_reply([{"role": "user", "content": "Hi"}])


@patch("services.ai_service.requests.post")
def test_generate_reply_handles_timeout(mock_post):
    mock_post.side_effect = requests.Timeout("timed out")
    service = AIService()
    with pytest.raises(AITimeoutError):
        service.generate_reply([{"role": "user", "content": "Hi"}])


@patch("services.ai_service.requests.post")
def test_generate_reply_handles_malformed_and_empty_responses(mock_post):
    service = AIService()

    mock_post.return_value = _mock_resp(200, {"unexpected": "shape"})
    with pytest.raises(AIServiceError):
        service.generate_reply([{"role": "user", "content": "Hi"}])

    mock_post.return_value = _mock_resp(200, {"message": {"content": "   "}})
    with pytest.raises(AIServiceError):
        service.generate_reply([{"role": "user", "content": "Hi"}])
