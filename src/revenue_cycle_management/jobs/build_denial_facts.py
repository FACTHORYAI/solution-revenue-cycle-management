"""Build the denial facts: one row per claim line with its resolution and RCA attributes."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import DENIAL_FACTS

INPUTS = ("claim_lines", "remit_adjudications", "denial_appeals", "ref_carc")
OUTPUTS = ("denial_facts",)


@dataclass(frozen=True)
class Params:
    """Parameters for the denial facts."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return one denial fact per claim line with its status, CARC and root cause."""
    table = run_query(io.read_sql("build_denial_facts"), inputs)
    return {"denial_facts": align(table, DENIAL_FACTS)}
