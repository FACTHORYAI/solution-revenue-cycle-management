<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/FACTHORYAI/.github/main/brand/word-mark-only-mono.svg">
    <img alt="Facthory" src="https://raw.githubusercontent.com/FACTHORYAI/.github/main/brand/word-mark-only.svg" width="360">
  </picture>
</p>

# Revenue Cycle Management

Check claims documents for invalid or non-billable codes, route uncertain ones to review, and analyse denial trends, in Facthory.

![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-blue) ![Runs on Facthory](https://img.shields.io/badge/runs%20on-Facthory-1f6feb) ![Status: install coming](https://img.shields.io/badge/status-install%20coming-lightgrey)

> **Install coming.** This is a Facthory solution: its data, analysis code, agent skill and starting pages load into a Facthory workspace as a ready project. Installing from this page is not available yet; this repository is being prepared for it.

## What it does

Check claims documents for invalid or non-billable codes, route uncertain ones to review, and analyse denial trends, in Facthory.

## How it will work in Facthory

- You install it into a workspace and get a project: sample data, the analysis, the agent's instructions and starting pages.
- Its results are tables and pages in your workspace, so you can query them, chart them and ask the agent about them, inside your permissions.
- Sample data in this repository is synthetic or openly licensed. No real patient data.

## Not for billing decisions

This is software for research and analytics. It is not a billing or claims system and must not be used to submit, appeal or adjudicate claims on its own. Results can be wrong; a qualified person reviews them.

## Licence

Apache-2.0. See [LICENSE](LICENSE). "Facthory" and the Facthory logo are trademarks of their owner and are not covered by that licence.

## Jobs

| Job | What it does | Inputs | Outputs |
| --- | --- | --- | --- |
| `prepare_documents` | Keeps the claims documents that carry an id, a path and text | `documents_raw` | `documents` |
| `extract_documents` | Extracts the document type and the structured identifiers (member id, payer, codes, amounts) with confidence | `documents` | `document_extractions`, `extracted_identifiers`, `rejected_extractions` |
| `validate_codes` | Classifies each extracted code (ICD-10-CM, CPT, HCPCS) and validates it against the reference sets as valid, invalid or non-billable | `extracted_identifiers`, `ref_icd10_cm`, `ref_cpt_hcpcs` | `validated_codes`, `document_code_summary` |
| `score_documents` | Blends the four confidence signals (extraction 50%, classification 20%, parsing 15%, completeness 15%), auto-verifies the confident and clean documents, and routes the rest to review with reasons | `document_extractions`, `document_code_summary`, `extracted_identifiers` | `document_scores`, `review_queue` |
| `build_denial_facts` | Builds one denial fact per claim line: resolution status, CARC, root cause group, cycle stage, controllability and money | `claim_lines`, `remit_adjudications`, `denial_appeals`, `ref_carc` | `denial_facts` |
| `denial_summary` | Denial trends by payer, reason, service line and remit month | `denial_facts` | `denial_by_payer`, `denial_by_reason`, `denial_by_service_line`, `denial_trend` |
| `document_summary` | Document status split and validated-code status split | `document_scores`, `validated_codes` | `document_summary`, `code_status_summary` |

`extract_documents` takes a `TextModel` (see `src/revenue_cycle_management/text/interface.py`) as a third argument; Facthory provides model access, and every answer is validated before it becomes a row. Named measures live in `metrics/`.

## Data

The sample tables in `data/sample/` are synthetic and openly licensed (CC0-1.0): claims documents, reference code sets, the synthetic claims feed and the derived tables. See [data/README.md](data/README.md) for one row per file with origin and licence. No real patient, payer or claim data.

## Run it locally

```
uv sync
uv run python -m revenue_cycle_management extract_documents --model-answers tests/recorded_answers.json
uv run python -m revenue_cycle_management validate_codes
uv run python -m revenue_cycle_management score_documents --auto-verify-threshold 0.92
uv run python -m revenue_cycle_management denial_summary
uv run pytest
```

`uv run python -m revenue_cycle_management --help` lists every job; each job has its own `--help`. `extract_documents` additionally takes `--model-answers <file>` with a recorded-answers JSON (see `tests/recorded_answers.json`), since it reads documents through a model behind `text.interface`; the other jobs run without any model.

A document is auto-verified only when its blended confidence reaches the threshold, it has no invalid or non-billable code, and it carries a member ID; everything else goes to `review_queue` with its reasons. Denial facts resolve each claim line to a status (paid first pass, paid after correction, overturned on appeal, written off, voided duplicate, open or pending) and carry the CARC root cause for analysis.
