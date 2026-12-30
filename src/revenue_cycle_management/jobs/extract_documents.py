"""Extract the document type and the structured identifiers from claims documents."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align
from revenue_cycle_management.schemas import (
    DOCUMENT_EXTRACTIONS,
    EXTRACTED_IDENTIFIERS,
    REJECTED_EXTRACTIONS,
)
from revenue_cycle_management.text.interface import TextModel
from revenue_cycle_management.text.parse import parse_object, validate_extraction_item

INPUTS = ("documents",)
OUTPUTS = ("document_extractions", "extracted_identifiers", "rejected_extractions")

REQUIRED_FIELDS = ("member_id", "payer", "service_date")


@dataclass(frozen=True)
class Params:
    """Parameters for document extraction."""


def run(inputs: dict[str, pa.Table], params: Params, model: TextModel) -> dict[str, pa.Table]:
    """Return the document type, the identifiers, and every answer that failed validation."""
    documents = inputs["documents"]
    instructions = io.read_prompt("extract_document")
    extraction_rows: list[dict] = []
    identifier_rows: list[dict] = []
    rejected: list[dict] = []
    for document in documents.to_pylist():
        answer = model.complete(instructions, document["text"])
        try:
            item = parse_object(answer)
            reason = validate_extraction_item(item)
        except ValueError as error:
            reason = str(error)
        if reason:
            rejected.append(
                {
                    "document_id": document["document_id"],
                    "reason": reason,
                    "model_answer": answer,
                }
            )
            continue
        identifiers = [
            {
                "document_id": document["document_id"],
                "document_path": document["document_path"],
                "field_name": identifier["field_name"].strip().lower(),
                "field_value": identifier["field_value"].strip(),
                "confidence": float(identifier["confidence"]),
            }
            for identifier in item["identifiers"]
        ]
        identifier_rows.extend(identifiers)
        extraction_rows.append(
            {
                "document_id": document["document_id"],
                "document_path": document["document_path"],
                "document_type": item["document_type"],
                "classification_confidence": float(item["classification_confidence"]),
                "parsing_confidence": float(item["parsing_confidence"]),
                "extraction_confidence": _mean_confidence(identifiers),
                "completeness": _completeness(identifiers),
            }
        )
    return {
        "document_extractions": align(
            pa.Table.from_pylist(extraction_rows, schema=DOCUMENT_EXTRACTIONS), DOCUMENT_EXTRACTIONS
        ),
        "extracted_identifiers": align(
            pa.Table.from_pylist(identifier_rows, schema=EXTRACTED_IDENTIFIERS),
            EXTRACTED_IDENTIFIERS,
        ),
        "rejected_extractions": align(
            pa.Table.from_pylist(rejected, schema=REJECTED_EXTRACTIONS), REJECTED_EXTRACTIONS
        ),
    }


def _mean_confidence(identifiers: list[dict]) -> float:
    """Return the mean confidence of the extracted identifiers, 0 when there are none."""
    if not identifiers:
        return 0.0
    return round(sum(row["confidence"] for row in identifiers) / len(identifiers), 4)


def _completeness(identifiers: list[dict]) -> float:
    """Return the share of the required fields that were extracted."""
    present = {row["field_name"] for row in identifiers}
    found = sum(1 for field in REQUIRED_FIELDS if field in present)
    return round(found / len(REQUIRED_FIELDS), 4)
