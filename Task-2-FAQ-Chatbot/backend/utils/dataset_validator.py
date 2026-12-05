from pathlib import Path
from typing import Any
from services.faq_service import (
    FAQValidationError,
    REQUIRED_FAQ_FIELDS,
    load_faqs,
    validate_faqs,
)

REQUIRED_FIELDS = REQUIRED_FAQ_FIELDS
DatasetValidationError = FAQValidationError


def load_faqs_json(dataset_path: str | Path) -> list[dict[str, Any]]:
    """Load and parse the FAQ JSON dataset from disk."""
    return load_faqs(dataset_path)


def validate_faq_records(
    records: list[dict[str, Any]],
    min_count: int = 50,
) -> dict[str, Any]:
    """Validate FAQ schema, data types, duplicate IDs, and duplicate questions."""
    return validate_faqs(records, min_count=min_count, allowed_categories=None)
