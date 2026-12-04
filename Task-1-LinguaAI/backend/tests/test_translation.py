from unittest.mock import Mock, patch
import requests
from app import create_app
from config import Config


class OllamaTestConfig(Config):
    TESTING = True
    OLLAMA_URL = "http://localhost:11434"
    OLLAMA_MODEL = "llama3.2:3b"
    REQUEST_TIMEOUT = 30
    MAX_TEXT_LENGTH = 5000


def _mock_response(status_code: int, json_data: dict):
    mock_resp = Mock(spec=requests.Response)
    mock_resp.status_code = status_code
    mock_resp.ok = 200 <= status_code < 300
    mock_resp.json.return_value = json_data
    return mock_resp


def test_get_languages_returns_supported_list():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.get("/api/languages")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    codes = {lang["code"] for lang in data["data"]}
    assert {"en", "ta", "hi", "es", "fr"}.issubset(codes)


def test_translate_empty_input_returns_400():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "   ", "source_language": "en", "target_language": "ta"},
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_translate_invalid_language_code_returns_400():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "Hello",
            "source_language": "invalid_lang!",
            "target_language": "ta",
        },
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_translate_same_source_and_target_returns_400():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "en"},
    )
    assert resp.status_code == 400
    assert "different" in resp.get_json()["message"].lower()


@patch("services.translation_service.requests.post")
def test_translate_english_to_tamil(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"message": {"role": "assistant", "content": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"}},
    )

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "Hello, how are you?",
            "source_language": "en",
            "target_language": "ta",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["translated_text"] == "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"
    assert data["source_language"] == "en"
    assert data["target_language"] == "ta"
    assert data["model"] == "llama3.2:3b"

    url, kwargs = mock_post.call_args[0][0], mock_post.call_args[1]
    assert url == "http://localhost:11434/api/chat"
    assert kwargs["json"]["model"] == "llama3.2:3b"
    assert kwargs["json"]["stream"] is False


@patch("services.translation_service.requests.post")
def test_translate_tamil_to_english(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"message": {"role": "assistant", "content": "Hello, how are you?"}},
    )

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
            "source_language": "ta",
            "target_language": "en",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["translated_text"] == "Hello, how are you?"


@patch("services.translation_service.requests.post")
def test_translate_english_to_hindi(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"message": {"role": "assistant", "content": "नमस्ते दुनिया"}},
    )

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello world", "source_language": "en", "target_language": "hi"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["translated_text"] == "नमस्ते दुनिया"


@patch("services.translation_service.requests.post")
def test_translate_auto_detect_source_language(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"message": {"role": "assistant", "content": "Good morning"}},
    )

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "Buenos días",
            "source_language": "auto",
            "target_language": "en",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["translated_text"] == "Good morning"
    assert data["source_language"] == "auto"

    system_msg = mock_post.call_args[1]["json"]["messages"][0]["content"]
    assert "automatically detect" in system_msg.lower()


@patch("services.translation_service.requests.post")
def test_translate_missing_model_returns_503(mock_post):
    mock_post.return_value = _mock_response(
        404,
        {"error": "model 'llama3.2:3b' not found"},
    )

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "es"},
    )
    assert resp.status_code == 503
    assert "ollama pull" in resp.get_json()["message"].lower()


@patch("services.translation_service.requests.post")
def test_translate_timeout_returns_504(mock_post):
    mock_post.side_effect = requests.Timeout("timed out")

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 504
    assert resp.get_json()["success"] is False


@patch("services.translation_service.requests.post")
def test_translate_connection_failure_returns_503(mock_post):
    mock_post.side_effect = requests.ConnectionError("connection refused")

    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 503
    assert "ollama" in resp.get_json()["message"].lower()


def test_translate_text_exceeds_max_length_returns_400():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "a" * 5001,
            "source_language": "en",
            "target_language": "ta",
        },
    )
    assert resp.status_code == 400


def test_translate_oversized_payload_returns_413():
    app = create_app(OllamaTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "x" * (70 * 1024),
            "source_language": "en",
            "target_language": "ta",
        },
    )
    assert resp.status_code == 413
