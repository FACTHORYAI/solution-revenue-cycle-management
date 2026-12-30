"""Score the documents and route the uncertain ones to the review queue."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import DOCUMENT_SCORES, REVIEW_QUEUE

INPUTS = ("document_extractions", "document_code_summary", "extracted_identifiers")
OUTPUTS = ("document_scores", "review_queue")


@dataclass(frozen=True)
class Params:
    """Parameters for document scoring."""

    auto_verify_threshold: float = 0.92


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the confidence scores and the documents that need a human reviewer."""
    if not 0.0 <= params.auto_verify_threshold <= 1.0:
        message = (
            f"Parameter auto_verify_threshold is {params.auto_verify_threshold}; "
            "it must be between 0 and 1"
        )
        raise ValueError(message)
    scores = run_query(
        io.read_sql("score_documents"),
        inputs,
        {"auto_verify_threshold": params.auto_verify_threshold},
    )
    aligned_scores = align(scores, DOCUMENT_SCORES)
    queue = run_query(io.read_sql("review_queue"), {"document_scores": aligned_scores})
    return {
        "document_scores": aligned_scores,
        "review_queue": align(queue, REVIEW_QUEUE),
    }
