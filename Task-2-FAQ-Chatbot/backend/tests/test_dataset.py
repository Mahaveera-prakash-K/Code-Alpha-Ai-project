from pathlib import Path
import pytest
from utils.dataset_validator import (
    DatasetValidationError,
    load_faqs_json,
    validate_faq_records,
)

DATASET_PATH = Path(__file__).resolve().parent.parent / "dataset" / "faqs.json"


def test_faqs_dataset_is_valid_and_has_at_least_50_entries():
    """Validate the real backend/dataset/faqs.json knowledge base."""
    records = load_faqs_json(DATASET_PATH)
    summary = validate_faq_records(records, min_count=50)

    assert summary["total_faqs"] >= 50
    assert summary["unique_ids"] == summary["total_faqs"]
    assert summary["unique_question_variants"] >= summary["total_faqs"] * 2
    assert len(summary["categories"]) >= 4


def test_validator_rejects_duplicate_ids():
    records = [
        {
            "id": "faq-dup",
            "category": "General",
            "question": "First question?",
            "alternate_questions": ["Alt first?"],
            "answer": "First answer.",
            "tags": ["test"],
        },
        {
            "id": "faq-dup",
            "category": "General",
            "question": "Second question?",
            "alternate_questions": ["Alt second?"],
            "answer": "Second answer.",
            "tags": ["test"],
        },
    ]
    with pytest.raises(DatasetValidationError, match="Duplicate FAQ ID"):
        validate_faq_records(records, min_count=1)


def test_validator_rejects_duplicate_questions_case_insensitive():
    records = [
        {
            "id": "faq-1",
            "category": "General",
            "question": "How do I submit?",
            "alternate_questions": ["Where do I submit?"],
            "answer": "Use the official form.",
            "tags": ["test"],
        },
        {
            "id": "faq-2",
            "category": "General",
            "question": "  how do i submit? ",
            "alternate_questions": ["Submission link?"],
            "answer": "Use the official form.",
            "tags": ["test"],
        },
    ]
    with pytest.raises(DatasetValidationError, match="Duplicate question"):
        validate_faq_records(records, min_count=1)


def test_validator_rejects_missing_required_field():
    records = [
        {
            "id": "faq-1",
            "category": "General",
            "question": "Missing answer?",
            "alternate_questions": ["No answer field?"],
            "tags": ["test"],
        }
    ]
    with pytest.raises(DatasetValidationError, match="missing required field"):
        validate_faq_records(records, min_count=1)


def test_validator_rejects_invalid_types():
    records = [
        {
            "id": "faq-1",
            "category": "General",
            "question": "Valid question?",
            "alternate_questions": "Not a list",
            "answer": "Valid answer.",
            "tags": ["test"],
        }
    ]
    with pytest.raises(DatasetValidationError, match="non-empty list"):
        validate_faq_records(records, min_count=1)


def test_loader_rejects_malformed_json_file(tmp_path):
    bad_file = tmp_path / "malformed.json"
    bad_file.write_text("{not valid json", encoding="utf-8")

    with pytest.raises(DatasetValidationError, match="Invalid JSON"):
        load_faqs_json(bad_file)


def test_loader_rejects_non_array_root(tmp_path):
    obj_file = tmp_path / "object.json"
    obj_file.write_text('{"id": "faq-1"}', encoding="utf-8")

    with pytest.raises(DatasetValidationError, match="JSON array"):
        load_faqs_json(obj_file)
