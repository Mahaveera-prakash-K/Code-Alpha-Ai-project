import json
from pathlib import Path
from typing import Any, Optional
from config import Config

ALLOWED_CATEGORIES: frozenset[str] = frozenset(
    {
        "Internship & Program",
        "Projects & Submissions",
        "Technical Setup & APIs",
        "Git & GitHub Workflow",
        "Security & Best Practices",
        "Support & Certificates",
    }
)

REQUIRED_FAQ_FIELDS: tuple[str, ...] = (
    "id",
    "category",
    "question",
    "alternate_questions",
    "answer",
    "tags",
)


class FAQValidationError(ValueError):
    """Raised when FAQ dataset validation fails."""


def load_faqs(dataset_path: Optional[str | Path] = None) -> list[dict[str, Any]]:
    """Load FAQ records from a JSON file."""
    path = Path(dataset_path or Config.FAQ_DATASET_PATH)
    if not path.is_file():
        raise FAQValidationError(f"FAQ dataset file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise FAQValidationError(f"Invalid JSON in FAQ dataset: {exc}") from exc

    if not isinstance(data, list):
        raise FAQValidationError("FAQ dataset root must be a JSON array.")

    return data


def validate_faqs(
    records: list[dict[str, Any]],
    min_count: int = 50,
    allowed_categories: Optional[frozenset[str]] = ALLOWED_CATEGORIES,
) -> dict[str, Any]:
    """Validate FAQ schema, types, categories, duplicate IDs, and duplicate questions."""
    if not isinstance(records, list) or len(records) == 0:
        raise FAQValidationError("FAQ list cannot be empty.")

    if len(records) < min_count:
        raise FAQValidationError(
            f"Expected at least {min_count} FAQs, found {len(records)}."
        )

    seen_ids: set[str] = set()
    seen_questions: set[str] = set()
    categories: dict[str, int] = {}

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise FAQValidationError(
                f"Record at index {index} must be a JSON object."
            )

        for field in REQUIRED_FAQ_FIELDS:
            if field not in record:
                raise FAQValidationError(
                    f"Record at index {index} is missing required field '{field}'."
                )

        for str_field in ("id", "category", "question", "answer"):
            val = record[str_field]
            if not isinstance(val, str) or not val.strip():
                raise FAQValidationError(
                    f"Record at index {index} has invalid or empty '{str_field}'."
                )

        faq_id = record["id"].strip()
        if faq_id in seen_ids:
            raise FAQValidationError(f"Duplicate FAQ ID detected: '{faq_id}'.")
        seen_ids.add(faq_id)

        category = record["category"].strip()
        if allowed_categories is not None and category not in allowed_categories:
            raise FAQValidationError(f"Invalid category '{category}' in '{faq_id}'.")

        alt_questions = record["alternate_questions"]
        if not isinstance(alt_questions, list) or len(alt_questions) == 0:
            raise FAQValidationError(
                f"Record '{faq_id}' must have a non-empty list of 'alternate_questions'."
            )

        tags = record["tags"]
        if not isinstance(tags, list) or len(tags) == 0:
            raise FAQValidationError(
                f"Record '{faq_id}' must have a non-empty list of 'tags'."
            )
        for tag in tags:
            if not isinstance(tag, str) or not tag.strip():
                raise FAQValidationError(
                    f"Record '{faq_id}' contains an invalid tag."
                )

        for variant in [record["question"], *alt_questions]:
            if not isinstance(variant, str) or not variant.strip():
                raise FAQValidationError(
                    f"Record '{faq_id}' contains an empty or non-string question variant."
                )
            normalized = " ".join(variant.strip().lower().split())
            if normalized in seen_questions:
                raise FAQValidationError(
                    f"Duplicate question detected in '{faq_id}': '{variant}'."
                )
            seen_questions.add(normalized)

        categories[category] = categories.get(category, 0) + 1

    return {
        "total_faqs": len(records),
        "unique_ids": len(seen_ids),
        "unique_question_variants": len(seen_questions),
        "categories": categories,
    }


def get_faq_by_id(
    faq_id: str,
    faqs: Optional[list[dict[str, Any]]] = None,
) -> Optional[dict[str, Any]]:
    """Return a single FAQ record matching `faq_id`, or None if not found."""
    if not isinstance(faq_id, str) or not faq_id.strip():
        return None
    records = faqs if faqs is not None else load_faqs()
    target = faq_id.strip()
    for item in records:
        if item.get("id") == target:
            return item
    return None


def get_faqs_by_category(
    category: str,
    faqs: Optional[list[dict[str, Any]]] = None,
) -> list[dict[str, Any]]:
    """Return all FAQ records belonging to `category` (case-insensitive)."""
    if not isinstance(category, str) or not category.strip():
        return []
    records = faqs if faqs is not None else load_faqs()
    target = category.strip().lower()
    return [
        item
        for item in records
        if isinstance(item.get("category"), str)
        and item["category"].strip().lower() == target
    ]
