"""Prepare the claims documents: keep the rows that carry an id, a path and text."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import DOCUMENTS

INPUTS = ("documents_raw",)
OUTPUTS = ("documents",)


@dataclass(frozen=True)
class Params:
    """Parameters for document preparation."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the documents that carry an identifier, a path and some text."""
    table = run_query(io.read_sql("prepare_documents"), inputs)
    return {"documents": align(table, DOCUMENTS)}
