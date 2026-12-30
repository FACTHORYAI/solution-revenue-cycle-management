"""Document and code validation summaries."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import CODE_STATUS_SUMMARY, DOCUMENT_SUMMARY

INPUTS = ("document_scores", "validated_codes")
OUTPUTS = ("document_summary", "code_status_summary")


@dataclass(frozen=True)
class Params:
    """Parameters for the document summary."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the document status split and the validated-code status split."""
    return {
        "document_summary": align(
            run_query(io.read_sql("document_summary"), inputs), DOCUMENT_SUMMARY
        ),
        "code_status_summary": align(
            run_query(io.read_sql("code_status_summary"), inputs), CODE_STATUS_SUMMARY
        ),
    }
