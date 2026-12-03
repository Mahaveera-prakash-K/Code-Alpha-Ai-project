from unittest.mock import Mock, patch
import requests
from app import create_app
from config import Config


class ConfiguredTestConfig(Config):
    TESTING = True
    GOOGLE_TRANSLATE_API_KEY = "test-secret-api-key"
    MAX_TEXT_LENGTH = 5000


class UnconfiguredTestConfig(Config):
    TESTING = True
    GOOGLE_TRANSLATE_API_KEY = ""


def _mock_response(status_code: int, json_data: dict):
    mock_resp = Mock(spec=requests.Response)
    mock_resp.status_code = status_code
    mock_resp.ok = 200 <= status_code < 300
    mock_resp.json.return_value = json_data
    return mock_resp


def test_translate_requires_configured_api_key():
    app = create_app(UnconfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "ta"},
    )
    assert resp.status_code == 503
    data = resp.get_json()
    assert data["success"] is False
    assert "not configured" in data["message"].lower()


def test_translate_empty_input_returns_400():
    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "   ", "source_language": "en", "target_language": "ta"},
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_translate_invalid_language_code_returns_400():
    app = create_app(ConfiguredTestConfig)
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
    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "en"},
    )
    assert resp.status_code == 400
    assert "different" in resp.get_json()["message"].lower()


@patch("services.translation_service.requests.post")
def test_translate_success_explicit_languages(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {
            "data": {
                "translations": [
                    {"translatedText": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"}
                ]
            }
        },
    )

    app = create_app(ConfiguredTestConfig)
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
    assert data["original_text"] == "Hello, how are you?"
    assert data["translated_text"] == "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"
    assert data["source_language"] == "en"
    assert data["target_language"] == "ta"

    _, kwargs = mock_post.call_args
    assert kwargs["json"]["source"] == "en"
    assert kwargs["json"]["target"] == "ta"
    assert kwargs["timeout"] == ConfiguredTestConfig.REQUEST_TIMEOUT


@patch("services.translation_service.requests.post")
def test_translate_auto_detect_omits_source_and_returns_detected(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {
            "data": {
                "translations": [
                    {
                        "translatedText": "Hola mundo",
                        "detectedSourceLanguage": "en",
                    }
                ]
            }
        },
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "Hello world",
            "source_language": "auto",
            "target_language": "es",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["translated_text"] == "Hola mundo"
    assert data["detected_language"] == "en"
    assert data["source_language"] == "en"

    _, kwargs = mock_post.call_args
    assert "source" not in kwargs["json"]


@patch("services.translation_service.requests.post")
def test_translate_auth_error_returns_401_without_leaking_key(mock_post):
    mock_post.return_value = _mock_response(
        401,
        {"error": {"code": 401, "message": "API key not valid."}},
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 401
    data = resp.get_json()
    assert data["success"] is False
    assert ConfiguredTestConfig.GOOGLE_TRANSLATE_API_KEY not in resp.get_data(as_text=True)


@patch("services.translation_service.requests.post")
def test_translate_quota_error_returns_429(mock_post):
    mock_post.return_value = _mock_response(
        429,
        {"error": {"code": 429, "message": "User Rate Limit Exceeded"}},
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 429
    assert resp.get_json()["success"] is False


@patch("services.translation_service.requests.post")
def test_translate_unsupported_language_returns_400(mock_post):
    mock_post.return_value = _mock_response(
        400,
        {"error": {"code": 400, "message": "Invalid Value: target"}},
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "xx"},
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


@patch("services.translation_service.requests.post")
def test_translate_timeout_returns_504(mock_post):
    mock_post.side_effect = requests.Timeout("timed out")

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 504
    assert resp.get_json()["success"] is False


@patch("services.translation_service.requests.post")
def test_translate_network_failure_returns_502(mock_post):
    mock_post.side_effect = requests.ConnectionError("network unreachable")

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={"text": "Hello", "source_language": "en", "target_language": "fr"},
    )
    assert resp.status_code == 502
    assert resp.get_json()["success"] is False


@patch("services.translation_service.requests.get")
def test_get_languages_returns_supported_list(mock_get):
    mock_get.return_value = _mock_response(
        200,
        {
            "data": {
                "languages": [
                    {"language": "en", "name": "English"},
                    {"language": "ta", "name": "Tamil"},
                ]
            }
        },
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.get("/api/languages")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert len(data["data"]) == 2
    assert data["data"][0] == {"code": "en", "name": "English"}
    assert data["languages"][1] == {"code": "ta", "name": "Tamil"}


@patch("services.translation_service.requests.post")
def test_translate_tamil_to_english(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"data": {"translations": [{"translatedText": "Hello, how are you?"}]}},
    )

    app = create_app(ConfiguredTestConfig)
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
    assert data["success"] is True
    assert data["translated_text"] == "Hello, how are you?"
    assert data["source_language"] == "ta"
    assert data["target_language"] == "en"


@patch("services.translation_service.requests.post")
def test_translate_english_to_hindi(mock_post):
    mock_post.return_value = _mock_response(
        200,
        {"data": {"translations": [{"translatedText": "नमस्ते दुनिया"}]}},
    )

    app = create_app(ConfiguredTestConfig)
    client = app.test_client()

    resp = client.post(
        "/api/translate",
        json={
            "text": "Hello world",
            "source_language": "en",
            "target_language": "hi",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["translated_text"] == "नमस्ते दुनिया"
    assert data["source_language"] == "en"
    assert data["target_language"] == "hi"


def test_translate_text_exceeds_max_length_returns_400():
    app = create_app(ConfiguredTestConfig)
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
    assert "maximum limit" in resp.get_json()["message"].lower()


def test_translate_oversized_payload_returns_413():
    app = create_app(ConfiguredTestConfig)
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
    assert resp.get_json()["success"] is False
