import pytest
from services.faq_service import (
    ALLOWED_CATEGORIES,
    FAQValidationError,
    get_faq_by_id,
    get_faqs_by_category,
    load_faqs,
    validate_faqs,
)


def test_load_and_validate_official_faqs():
    records = load_faqs()
    summary = validate_faqs(records, min_count=50, allowed_categories=ALLOWED_CATEGORIES)
    assert summary["total_faqs"] == 52
    assert summary["unique_ids"] == 52


def test_get_faq_by_id_and_category():
    faqs = load_faqs()
    item = get_faq_by_id("faq-002", faqs)
    assert item is not None
    assert item["category"] == "Internship & Program"
    assert get_faq_by_id("nonexistent", faqs) is None

    git_faqs = get_faqs_by_category("Git & GitHub Workflow", faqs)
    assert len(git_faqs) == 8


def test_validate_faqs_rejects_empty_list():
    with pytest.raises(FAQValidationError, match="empty"):
        validate_faqs([], min_count=1)


def test_validate_faqs_rejects_invalid_category():
    bad = [
        {
            "id": "faq-1",
            "category": "Unknown Category",
            "question": "Q?",
            "alternate_questions": ["Alt?"],
            "answer": "A.",
            "tags": ["test"],
        }
    ]
    with pytest.raises(FAQValidationError, match="Invalid category"):
        validate_faqs(bad, min_count=1)


def test_validate_faqs_rejects_missing_question_or_answer():
    no_q = [
        {
            "id": "faq-1",
            "category": "Internship & Program",
            "alternate_questions": ["Alt?"],
            "answer": "A.",
            "tags": ["test"],
        }
    ]
    with pytest.raises(FAQValidationError, match="question"):
        validate_faqs(no_q, min_count=1)

    no_a = [
        {
            "id": "faq-1",
            "category": "Internship & Program",
            "question": "Q?",
            "alternate_questions": ["Alt?"],
            "tags": ["test"],
        }
    ]
    with pytest.raises(FAQValidationError, match="answer"):
        validate_faqs(no_a, min_count=1)
