"""The jobs of this solution: plain functions from named tables to named tables."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import pyarrow as pa

from revenue_cycle_management.jobs import (
    build_denial_facts,
    denial_summary,
    document_summary,
    extract_documents,
    prepare_documents,
    score_documents,
    validate_codes,
)


@dataclass(frozen=True)
class JobSpec:
    """One job: its callable, its parameter class and its input and output tables."""

    name: str
    description: str
    run: Callable[..., dict[str, pa.Table]]
    params_cls: type
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    needs_model: bool = False


REGISTRY: dict[str, JobSpec] = {
    spec.name: spec
    for spec in (
        JobSpec(
            name="prepare_documents",
            description="Prepare the claims documents: keep the rows with an id, a path and text.",
            run=prepare_documents.run,
            params_cls=prepare_documents.Params,
            inputs=prepare_documents.INPUTS,
            outputs=prepare_documents.OUTPUTS,
        ),
        JobSpec(
            name="extract_documents",
            description="Extract the document type and identifiers from claims documents.",
            run=extract_documents.run,
            params_cls=extract_documents.Params,
            inputs=extract_documents.INPUTS,
            outputs=extract_documents.OUTPUTS,
            needs_model=True,
        ),
        JobSpec(
            name="validate_codes",
            description="Validate extracted ICD-10-CM, CPT and HCPCS codes against reference sets.",
            run=validate_codes.run,
            params_cls=validate_codes.Params,
            inputs=validate_codes.INPUTS,
            outputs=validate_codes.OUTPUTS,
        ),
        JobSpec(
            name="score_documents",
            description="Score the documents and route the uncertain ones to the review queue.",
            run=score_documents.run,
            params_cls=score_documents.Params,
            inputs=score_documents.INPUTS,
            outputs=score_documents.OUTPUTS,
        ),
        JobSpec(
            name="build_denial_facts",
            description="Build one denial fact per claim line with resolution and RCA attributes.",
            run=build_denial_facts.run,
            params_cls=build_denial_facts.Params,
            inputs=build_denial_facts.INPUTS,
            outputs=build_denial_facts.OUTPUTS,
        ),
        JobSpec(
            name="denial_summary",
            description="Denial trends by payer, reason, service line and month.",
            run=denial_summary.run,
            params_cls=denial_summary.Params,
            inputs=denial_summary.INPUTS,
            outputs=denial_summary.OUTPUTS,
        ),
        JobSpec(
            name="document_summary",
            description="Document status split and validated-code status split.",
            run=document_summary.run,
            params_cls=document_summary.Params,
            inputs=document_summary.INPUTS,
            outputs=document_summary.OUTPUTS,
        ),
    )
}


def param_values(spec: JobSpec, args: Any) -> Any:
    """Build the job's Params instance from parsed command-line arguments."""
    values = {
        field.name: getattr(args, field.name)
        for field in spec.params_cls.__dataclass_fields__.values()
    }
    return spec.params_cls(**values)


def call_run(
    spec: JobSpec, inputs: dict[str, pa.Table], params: Any, model: Any
) -> dict[str, pa.Table]:
    """Call the job's run with the arguments its signature asks for."""
    if spec.needs_model:
        return spec.run(inputs=inputs, params=params, model=model)
    return spec.run(inputs=inputs, params=params)
