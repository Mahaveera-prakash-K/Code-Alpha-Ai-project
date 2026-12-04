from unittest.mock import patch
from nlp.preprocessing import TextPreprocessor, preprocess_text


def test_normal_question_preprocessing():
    preprocessor = TextPreprocessor()
    tokens = preprocessor.preprocess_tokens("How do I submit my completed tasks?")
    assert "how" in tokens
    assert "submit" in tokens
    assert "task" in tokens


def test_punctuation_and_repeated_spaces_handling():
    preprocessor = TextPreprocessor()
    result = preprocessor.preprocess(
        "   What   is   the   CodeAlpha   internship?!...   "
    )
    assert result == "what codealpha internship"


def test_empty_and_invalid_inputs_return_empty():
    preprocessor = TextPreprocessor()
    assert preprocessor.preprocess("") == ""
    assert preprocessor.preprocess("    \n\t  ") == ""
    assert preprocessor.preprocess("???!!!") == ""
    assert preprocessor.preprocess(None) == ""
    assert preprocessor.preprocess(12345) == ""
    assert preprocessor.preprocess_tokens(None) == []


def test_negation_words_are_preserved():
    preprocessor = TextPreprocessor()
    tokens_plain = preprocessor.preprocess_tokens("Do not submit copied code")
    tokens_contraction = preprocessor.preprocess_tokens("Can't I submit late?")
    tokens_never = preprocessor.preprocess_tokens("Never force push to main")

    assert "not" in tokens_plain
    assert "not" in tokens_contraction
    assert "never" in tokens_never


def test_lemmatization_and_determinism():
    preprocessor = TextPreprocessor()
    first = preprocessor.preprocess("Creating repositories and running tests")
    second = preprocessor.preprocess("Creating repositories and running tests")

    assert first == second
    assert "repository" in first
    assert "test" in first


def test_unusual_unicode_and_symbols():
    preprocessor = TextPreprocessor()
    result = preprocessor.preprocess("ＦＡＱｓ — １００%   working 🚀")
    assert "faq" in result
    assert "100" in result
    assert "work" in result


def test_graceful_fallback_when_nltk_resources_missing():
    with patch("nlp.preprocessing._has_nltk_resource", return_value=False):
        preprocessor = TextPreprocessor()
        tokens = preprocessor.preprocess_tokens("Don't expose API keys in code!")
        assert "not" in tokens
        assert "expose" in tokens
        assert "api" in tokens


def test_convenience_function():
    assert preprocess_text("Hello, how does Flask work?") == "hello how flask work"
