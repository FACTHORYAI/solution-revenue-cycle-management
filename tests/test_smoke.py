"""One smoke test per job, on the synthetic sample data."""

from __future__ import annotations

from pathlib import Path

import pytest

from revenue_cycle_management import io
from revenue_cycle_management.config import Settings
from revenue_cycle_management.jobs import REGISTRY, call_run
from revenue_cycle_management.jobs.score_documents import Params as ScoreParams
from revenue_cycle_management.schemas import (
    CODE_STATUS_SUMMARY,
    DENIAL_BY_PAYER,
    DENIAL_BY_REASON,
    DENIAL_BY_SERVICE_LINE,
    DENIAL_FACTS,
    DENIAL_TREND,
    DOCUMENT_CODE_SUMMARY,
    DOCUMENT_EXTRACTIONS,
    DOCUMENT_SCORES,
    DOCUMENT_SUMMARY,
    DOCUMENTS,
    EXTRACTED_IDENTIFIERS,
    REVIEW_QUEUE,
    VALIDATED_CODES,
)
from revenue_cycle_management.text.recorded import RecordedTextModel, load_answers

REPO = Path(__file__).resolve().parent.parent
SETTINGS = Settings(sample_dir=REPO / "data" / "sample", output_dir=REPO / "output")

SAMPLE_TABLES = (
    "documents_raw",
    "documents",
    "ref_icd10_cm",
    "ref_cpt_hcpcs",
    "ref_carc",
    "document_extractions",
    "extracted_identifiers",
    "validated_codes",
    "document_code_summary",
    "document_scores",
    "review_queue",
    "claim_lines",
    "remit_adjudications",
    "denial_appeals",
    "denial_facts",
    "denial_by_payer",
    "denial_by_reason",
    "denial_by_service_line",
    "denial_trend",
    "document_summary",
    "code_status_summary",
)


@pytest.fixture(scope="module")
def recorded_model() -> RecordedTextModel:
    return RecordedTextModel(load_answers(io.read_json(REPO / "tests" / "recorded_answers.json")))


@pytest.fixture(scope="module")
def tables() -> dict[str, object]:
    return {name: io.read_table(name, SETTINGS) for name in SAMPLE_TABLES}


def run_job(name: str, inputs: dict, model=None, params=None):
    spec = REGISTRY[name]
    return call_run(
        spec,
        inputs,
        params if params is not None else spec.params_cls(),
        model,
    )


def test_prepare_documents(tables: dict) -> None:
    outputs = run_job("prepare_documents", {"documents_raw": tables["documents_raw"]})
    assert outputs["documents"].schema.equals(DOCUMENTS)
    assert outputs["documents"].equals(tables["documents"].select(DOCUMENTS.names))
    assert outputs["documents"].num_rows == 10


def test_extract_documents(tables: dict, recorded_model: RecordedTextModel) -> None:
    outputs = run_job("extract_documents", {"documents": tables["documents"]}, recorded_model)
    assert outputs["document_extractions"].schema.equals(DOCUMENT_EXTRACTIONS)
    assert outputs["document_extractions"].equals(
        tables["document_extractions"].select(DOCUMENT_EXTRACTIONS.names)
    )
    assert outputs["extracted_identifiers"].schema.equals(EXTRACTED_IDENTIFIERS)
    assert outputs["extracted_identifiers"].equals(
        tables["extracted_identifiers"].select(EXTRACTED_IDENTIFIERS.names)
    )
    assert outputs["rejected_extractions"].num_rows == 0


def test_extract_documents_rejects_unknown_type(tables: dict) -> None:
    class UnknownTypeModel:
        def complete(self, instructions: str, text: str) -> str:
            return (
                '{"document_type": "not_a_type", "classification_confidence": 0.9, '
                '"parsing_confidence": 0.9, "identifiers": []}'
            )

    outputs = run_job(
        "extract_documents", {"documents": tables["documents"].slice(0, 1)}, UnknownTypeModel()
    )
    assert outputs["document_extractions"].num_rows == 0
    rejected = outputs["rejected_extractions"].to_pylist()
    assert len(rejected) == 1
    assert "document_type" in rejected[0]["reason"]


def test_validate_codes(tables: dict) -> None:
    outputs = run_job(
        "validate_codes",
        {
            "extracted_identifiers": tables["extracted_identifiers"],
            "ref_icd10_cm": tables["ref_icd10_cm"],
            "ref_cpt_hcpcs": tables["ref_cpt_hcpcs"],
        },
    )
    codes = outputs["validated_codes"]
    assert codes.schema.equals(VALIDATED_CODES)
    assert codes.equals(tables["validated_codes"].select(VALIDATED_CODES.names))
    statuses = {(row["document_id"], row["code"]): row["status"] for row in codes.to_pylist()}
    assert statuses[("doc_06", "M54.5")] == "non_billable"
    assert statuses[("doc_07", "E11.99")] == "invalid"
    assert statuses[("doc_01", "E11.9")] == "valid"

    summary = outputs["document_code_summary"]
    assert summary.schema.equals(DOCUMENT_CODE_SUMMARY)
    assert summary.equals(tables["document_code_summary"].select(DOCUMENT_CODE_SUMMARY.names))


def test_score_documents(tables: dict) -> None:
    outputs = run_job(
        "score_documents",
        {
            "document_extractions": tables["document_extractions"],
            "document_code_summary": tables["document_code_summary"],
            "extracted_identifiers": tables["extracted_identifiers"],
        },
    )
    scores = outputs["document_scores"]
    assert scores.schema.equals(DOCUMENT_SCORES)
    assert scores.equals(tables["document_scores"].select(DOCUMENT_SCORES.names))
    rows = {row["document_id"]: row for row in scores.to_pylist()}
    assert rows["doc_01"]["status"] == "auto_verified"
    assert rows["doc_06"]["status"] == "pending_review"
    assert "non_billable_code" in rows["doc_06"]["reasons"]
    assert "invalid_code" in rows["doc_07"]["reasons"]
    assert "missing_member_id" in rows["doc_08"]["reasons"]
    assert "low_confidence" in rows["doc_09"]["reasons"]

    queue = outputs["review_queue"]
    assert queue.schema.equals(REVIEW_QUEUE)
    assert queue.equals(tables["review_queue"].select(REVIEW_QUEUE.names))
    assert queue.num_rows == 4


def test_score_documents_rejects_bad_threshold(tables: dict) -> None:
    with pytest.raises(ValueError, match="auto_verify_threshold"):
        run_job(
            "score_documents",
            {
                "document_extractions": tables["document_extractions"],
                "document_code_summary": tables["document_code_summary"],
                "extracted_identifiers": tables["extracted_identifiers"],
            },
            params=ScoreParams(auto_verify_threshold=1.5),
        )


def test_build_denial_facts(tables: dict) -> None:
    outputs = run_job(
        "build_denial_facts",
        {
            "claim_lines": tables["claim_lines"],
            "remit_adjudications": tables["remit_adjudications"],
            "denial_appeals": tables["denial_appeals"],
            "ref_carc": tables["ref_carc"],
        },
    )
    facts = outputs["denial_facts"]
    assert facts.schema.equals(DENIAL_FACTS)
    assert facts.equals(tables["denial_facts"].select(DENIAL_FACTS.names))
    statuses = {row["final_status"] for row in facts.to_pylist()}
    assert "paid_first_pass" in statuses
    assert "overturned_on_appeal" in statuses
    assert "open_appeal" in statuses
    assert "voided_duplicate" in statuses
    by_claim = {(row["claim_id"], row["line_number"]): row for row in facts.to_pylist()}
    appealed = [row for row in facts.to_pylist() if row["final_status"] == "overturned_on_appeal"]
    assert appealed and all(row["recovered_amount"] > 0 for row in appealed)
    assert all(
        row["carc_code"] is not None for row in by_claim.values() if row["is_initially_denied"]
    )


def test_denial_summary(tables: dict) -> None:
    outputs = run_job("denial_summary", {"denial_facts": tables["denial_facts"]})
    assert outputs["denial_by_payer"].schema.equals(DENIAL_BY_PAYER)
    assert outputs["denial_by_payer"].equals(
        tables["denial_by_payer"].select(DENIAL_BY_PAYER.names)
    )
    assert outputs["denial_by_reason"].schema.equals(DENIAL_BY_REASON)
    assert outputs["denial_by_reason"].equals(
        tables["denial_by_reason"].select(DENIAL_BY_REASON.names)
    )
    assert outputs["denial_by_service_line"].schema.equals(DENIAL_BY_SERVICE_LINE)
    assert outputs["denial_by_service_line"].equals(
        tables["denial_by_service_line"].select(DENIAL_BY_SERVICE_LINE.names)
    )
    assert outputs["denial_trend"].schema.equals(DENIAL_TREND)
    assert outputs["denial_trend"].equals(tables["denial_trend"].select(DENIAL_TREND.names))
    assert sum(row["lines"] for row in outputs["denial_by_payer"].to_pylist()) == 36
    shares = sum(row["share"] for row in outputs["denial_by_reason"].to_pylist())
    assert shares == pytest.approx(1.0, abs=0.01)


def test_document_summary(tables: dict) -> None:
    outputs = run_job(
        "document_summary",
        {
            "document_scores": tables["document_scores"],
            "validated_codes": tables["validated_codes"],
        },
    )
    summary = outputs["document_summary"]
    assert summary.schema.equals(DOCUMENT_SUMMARY)
    assert summary.equals(tables["document_summary"].select(DOCUMENT_SUMMARY.names))
    rows = {row["status"]: row["documents"] for row in summary.to_pylist()}
    assert rows == {"auto_verified": 6, "pending_review": 4}

    codes = outputs["code_status_summary"]
    assert codes.schema.equals(CODE_STATUS_SUMMARY)
    assert codes.equals(tables["code_status_summary"].select(CODE_STATUS_SUMMARY.names))
    code_rows = {(row["code_system"], row["status"]): row["codes"] for row in codes.to_pylist()}
    assert code_rows[("icd10_cm", "non_billable")] == 1
    assert code_rows[("icd10_cm", "invalid")] == 1
