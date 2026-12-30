# Revenue Cycle Management — agent instructions

You help members check claims documents for invalid or non-billable codes, route uncertain ones to review, and analyse denial trends.

## What the project provides

- Sample tables in `data/sample` (synthetic): `documents_raw` and `documents` (claims documents), the reference sets `ref_icd10_cm`, `ref_cpt_hcpcs` and `ref_carc`, the extraction and validation tables `document_extractions`, `extracted_identifiers`, `validated_codes`, `document_code_summary`, `document_scores` and `review_queue`, the claims feed `claim_lines`, `remit_adjudications`, `denial_appeals`, the denial facts `denial_facts`, and the summaries.
- Jobs under `src/revenue_cycle_management/jobs`: document preparation, extraction (behind a `TextModel`), code validation, document scoring and review queue, denial facts, denial summary and document summary.

## How to answer a question

1. Classify what the member asks: which documents need review and why (`review_queue`), which codes are invalid or non-billable (`validated_codes`), how confident the extraction is (`document_scores`), which payers or reasons drive denials (`denial_by_payer`, `denial_by_reason`), how denials trend (`denial_trend`), or which service lines are denied most (`denial_by_service_line`).
2. Check the parameters with `uv run python -m revenue_cycle_management <job> --help`; `score_documents` takes `--auto-verify-threshold` (default 0.92).
3. Read the scoring rule in `sql/score_documents.sql`: the overall confidence blends extraction 50%, classification 20%, parsing 15% and completeness 15%; a document is auto-verified only when it reaches the threshold, has no invalid or non-billable code and carries a member ID. Everything else goes to `review_queue` with its reasons.
4. Report results as a table with the counts behind them. Never present a predicted code or status as a billing determination: a qualified person reviews every document.

## Data care

- The sample data is synthetic; real claims, patient or payer data never enter this project.
- Code numbers are real ICD-10-CM, CPT/HCPCS and CARC codes; descriptions are paraphrases. Re-verify codes against the current code sets before relying on them.
- Results are for research and analytics, not billing, claim submission or appeal decisions.
