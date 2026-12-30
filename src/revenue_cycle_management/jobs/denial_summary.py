"""Denial trends: by payer, reason, service line and month."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from revenue_cycle_management import io
from revenue_cycle_management.jobs._duck import align, run_query
from revenue_cycle_management.schemas import (
    DENIAL_BY_PAYER,
    DENIAL_BY_REASON,
    DENIAL_BY_SERVICE_LINE,
    DENIAL_TREND,
)

INPUTS = ("denial_facts",)
OUTPUTS = ("denial_by_payer", "denial_by_reason", "denial_by_service_line", "denial_trend")


@dataclass(frozen=True)
class Params:
    """Parameters for the denial summary."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the denial summaries by payer, reason, service line and month."""
    return {
        "denial_by_payer": align(
            run_query(io.read_sql("denial_by_payer"), inputs), DENIAL_BY_PAYER
        ),
        "denial_by_reason": align(
            run_query(io.read_sql("denial_by_reason"), inputs), DENIAL_BY_REASON
        ),
        "denial_by_service_line": align(
            run_query(io.read_sql("denial_by_service_line"), inputs), DENIAL_BY_SERVICE_LINE
        ),
        "denial_trend": align(run_query(io.read_sql("denial_trend"), inputs), DENIAL_TREND),
    }
