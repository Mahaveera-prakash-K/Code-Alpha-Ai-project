import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = ("id", "category", "question", "alternate_questions", "answer")


class DatasetValidationError(ValueError):
    """Raised when the FAQ dataset fails schema or integrity validation."""


def load_faqs_json(dataset_path: str | Path) -> list[dict[str, Any]]:
    """Load and parse the FAQ JSON dataset from disk."""
    path = Path(dataset_path)
    if not path.is_file():
        raise DatasetValidationError(f"FAQ dataset file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise DatasetValidationError(f"Invalid JSON in FAQ dataset: {exc}") from exc

    if not isinstance(data, list):
        raise DatasetValidationError("FAQ dataset root must be a JSON array.")

    return data


def validate_faq_records(
    records: list[dict[str, Any]],
    min_count: int = 50,
) -> dict[str, Any]:
    """Validate FAQ schema, data types, duplicate IDs, and duplicate questions.

    Returns a summary dictionary with counts and category breakdown.
    """
    if not isinstance(records, list):
        raise DatasetValidationError("Records must be provided as a list.")

    if len(records) < min_count:
        raise DatasetValidationError(
            f"Expected at least {min_count} FAQs, found {len(records)}."
        )

    seen_ids: set[str] = set()
    seen_questions: set[str] = set()
    categories: dict[str, int] = {}

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise DatasetValidationError(
                f"Record at index {index} must be a JSON object."
            )

        for field in REQUIRED_FIELDS:
            if field not in record:
                raise DatasetValidationError(
                    f"Record at index {index} is missing required field '{field}'."
                )

        for str_field in ("id", "category", "question", "answer"):
            val = record[str_field]
            if not isinstance(val, str) or not val.strip():
                raise DatasetValidationError(
                    f"Record at index {index} has invalid or empty '{str_field}'."
                )

        faq_id = record["id"].strip()
        if faq_id in seen_ids:
            raise DatasetValidationError(f"Duplicate FAQ ID detected: '{faq_id}'.")
        seen_ids.add(faq_id)

        alt_questions = record["alternate_questions"]
        if not isinstance(alt_questions, list) or len(alt_questions) == 0:
            raise DatasetValidationError(
                f"Record '{faq_id}' must have a non-empty list of 'alternate_questions'."
            )

        all_variants = [record["question"], *alt_questions]
        for variant in all_variants:
            if not isinstance(variant, str) or not variant.strip():
                raise DatasetValidationError(
                    f"Record '{faq_id}' contains an empty or non-string question variant."
                )
            normalized = " ".join(variant.strip().lower().split())
            if normalized in seen_questions:
                raise DatasetValidationError(
                    f"Duplicate question detected in '{faq_id}': '{variant}'."
                )
            seen_questions.add(normalized)

        category = record["category"].strip()
        categories[category] = categories.get(category, 0) + 1

    return {
        "total_faqs": len(records),
        "unique_ids": len(seen_ids),
        "unique_question_variants": len(seen_questions),
        "categories": categories,
    }
