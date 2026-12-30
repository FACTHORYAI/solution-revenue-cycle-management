"""Validate the extracted codes against the reference code sets."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import DOCUMENT_CODE_SUMMARY, VALIDATED_CODES

INPUTS = ("extracted_identifiers", "ref_icd10_cm", "ref_cpt_hcpcs")
OUTPUTS = ("validated_codes", "document_code_summary")


@dataclass(frozen=True)
class Params:
    """Parameters for code validation."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the validated codes and the per-document code summary."""
    codes = run_query(io.read_sql("validate_codes"), inputs)
    summary = run_query(
        io.read_sql("document_code_summary"),
        {"validated_codes": align(codes, VALIDATED_CODES)},
    )
    return {
        "validated_codes": align(codes, VALIDATED_CODES),
        "document_code_summary": align(summary, DOCUMENT_CODE_SUMMARY),
    }
