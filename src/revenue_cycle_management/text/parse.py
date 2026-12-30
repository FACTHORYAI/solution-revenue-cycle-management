"""Parse and validate model answers before they become table rows."""

from __future__ import annotations

import json

DOCUMENT_TYPES = (
    "referral_workqueue",
    "prior_authorization",
    "denial_management",
    "explanation_of_benefits",
    "lab_results",
    "clinical_notes",
)


def parse_object(answer: str) -> dict:
    """Parse a model answer that must be one JSON object."""
    try:
        item = json.loads(answer)
    except json.JSONDecodeError as error:
        message = f"model answer is not JSON: {error.msg} at position {error.pos}"
        raise ValueError(message) from error
    if not isinstance(item, dict):
        message = "model answer is not a JSON object"
        raise ValueError(message)
    return item


def _check_confidence(value: object, name: str) -> str:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return f"{name} is not a number"
    if not 0 <= float(value) <= 1:
        return f"{name} is not between 0 and 1"
    return ""


def validate_extraction_item(item: dict) -> str:
    """Return the reason the extraction is rejected, or "" when it is valid."""
    if item.get("document_type") not in DOCUMENT_TYPES:
        return f"document_type is not one of {DOCUMENT_TYPES}"
    for name in ("classification_confidence", "parsing_confidence"):
        reason = _check_confidence(item.get(name), name)
        if reason:
            return reason
    identifiers = item.get("identifiers")
    if not isinstance(identifiers, list):
        return "identifiers is not a list"
    for identifier in identifiers:
        if not isinstance(identifier, dict):
            return "an identifier is not an object"
        for key in ("field_name", "field_value"):
            value = identifier.get(key)
            if not isinstance(value, str) or not value.strip():
                return f"identifier has a missing or empty {key}"
        reason = _check_confidence(identifier.get("confidence"), "identifier confidence")
        if reason:
            return reason
    return ""
