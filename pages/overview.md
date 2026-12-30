# Revenue Cycle Management

Check claims documents for invalid or non-billable codes, route uncertain ones to review, and analyse denial trends.

## Start here

1. Look at the sample tables in `data/sample` (synthetic): `documents_raw` holds 10 claims documents, `ref_icd10_cm`, `ref_cpt_hcpcs` and `ref_carc` hold the reference code sets, and `claim_lines` / `remit_adjudications` / `denial_appeals` hold the synthetic claims feed.
2. Follow the document pipeline: `prepare_documents` → `extract_documents` (document type and identifiers behind a text model) → `validate_codes` (valid, invalid or non-billable) → `score_documents` (blend of four confidence signals, auto-verify or review queue).
3. Follow the denial pipeline: `build_denial_facts` (resolution status, CARC, root cause and money per claim line) → `denial_summary` (by payer, reason, service line and month).
4. Ask a question:

| Question | Job |
| --- | --- |
| Which documents need review, and why? | `score_documents` (`review_queue`) |
| Which codes are invalid or non-billable? | `validate_codes` (`validated_codes`) |
| How confident is the extraction? | `extract_documents` / `score_documents` |
| Which payers deny most? | `denial_summary` (`denial_by_payer`) |
| Which denial reasons dominate? | `denial_summary` (`denial_by_reason`) |
| How do denials trend over time? | `denial_summary` (`denial_trend`) |

Named measures for auto-verification, invalid codes and denial rate live in `metrics/`.

## Notes

- The sample data is synthetic; real claims, patient or payer data never enter this project.
- `extract_documents` needs a text model behind `revenue_cycle_management.text.interface`; a recorded stand-in exists for tests and demos. The other jobs run without any model.
- A predicted code or status is a suggestion for a qualified reviewer, not a billing determination.
- Results are for research and analytics, not billing, claim submission or appeal decisions.
