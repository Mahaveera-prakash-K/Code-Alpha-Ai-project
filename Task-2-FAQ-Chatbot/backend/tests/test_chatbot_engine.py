import json
from pathlib import Path
from nlp.chatbot_engine import DEFAULT_FALLBACK_MESSAGE, FAQChatbotEngine


def test_exact_question_match():
    engine = FAQChatbotEngine(similarity_threshold=0.32)
    result = engine.match("How long does the CodeAlpha internship last?")

    assert result["matched"] is True
    assert result["faq_id"] == "faq-002"
    assert result["similarity_score"] >= 0.9
    assert "four weeks" in result["answer"].lower()


def test_alternate_phrasing_match():
    engine = FAQChatbotEngine(similarity_threshold=0.32)
    result = engine.match("How many weeks is the CodeAlpha program?")

    assert result["matched"] is True
    assert result["faq_id"] == "faq-002"
    assert result["similarity_score"] >= 0.9


def test_related_question_match():
    engine = FAQChatbotEngine(similarity_threshold=0.32)
    result = engine.match("How can I check if my Flask API server is running?")

    assert result["matched"] is True
    assert result["faq_id"] == "faq-024"
    assert "/api/health" in result["answer"]


def test_unrelated_question_triggers_fallback():
    engine = FAQChatbotEngine(similarity_threshold=0.32)
    result = engine.match("What is the recipe for chocolate chip cookies?")

    assert result["matched"] is False
    assert result["faq_id"] is None
    assert result["answer"] == DEFAULT_FALLBACK_MESSAGE
    assert result["similarity_score"] < 0.32


def test_empty_and_invalid_question_triggers_fallback():
    engine = FAQChatbotEngine(similarity_threshold=0.32)

    for bad_input in ("", "   ", "???!!!", None):
        result = engine.match(bad_input)
        assert result["matched"] is False
        assert result["similarity_score"] == 0.0
        assert result["answer"] == DEFAULT_FALLBACK_MESSAGE


def test_low_similarity_threshold_triggers_fallback():
    strict_engine = FAQChatbotEngine(similarity_threshold=0.95)
    result = strict_engine.match("How do I fix CORS issues in my browser?")

    assert result["matched"] is False
    assert result["answer"] == DEFAULT_FALLBACK_MESSAGE
    assert 0.0 < result["similarity_score"] < 0.95


def test_faq_with_multiple_alternate_questions_picks_parent_faq():
    custom_faqs = [
        {
            "id": "faq-custom-1",
            "category": "Setup",
            "question": "How do I install dependencies?",
            "alternate_questions": [
                "How to set up Python packages from requirements.txt?",
                "Command to install backend libraries?",
                "How do I run pip install?",
            ],
            "answer": "Run pip install -r requirements.txt inside your virtual environment.",
            "tags": ["setup", "pip"],
        }
    ]
    engine = FAQChatbotEngine(
        faqs=custom_faqs,
        min_dataset_count=1,
        similarity_threshold=0.25,
    )
    result = engine.match("What command installs backend libraries?")

    assert result["matched"] is True
    assert result["faq_id"] == "faq-custom-1"
    assert "requirements.txt" in result["answer"]
    assert len(result["top_matches"]) == 1


def test_evaluation_dataset_top_1_accuracy():
    eval_path = Path(__file__).resolve().parent / "eval_dataset.json"
    eval_cases = json.loads(eval_path.read_text(encoding="utf-8"))

    engine = FAQChatbotEngine(similarity_threshold=0.32)
    correct = 0
    for case in eval_cases:
        result = engine.match(case["query"])
        if result["matched"] and result["faq_id"] == case["expected_faq_id"]:
            correct += 1

    accuracy = correct / len(eval_cases)
    assert len(eval_cases) == 15
    assert accuracy >= 0.85
