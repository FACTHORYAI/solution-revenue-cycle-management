# Sample data

Every file below is synthetic, generated for this repository from hand-written claims
documents and a seeded claim-line generator; no real patient, payer or claim data.
Licence: CC0-1.0. The folder is about 70 KB in total, far under the 5 MB per file and
20 MB per folder limits.

| File | What it is | Where it came from | Licence | Synthetic |
| --- | --- | --- | --- | --- |
| `documents_raw.parquet` | 10 claims documents (referral, prior auth, denial notice, EOB, lab report, clinical note) with text | Hand-written for this repository | CC0-1.0 | yes |
| `documents.parquet` | The documents with an id, a path and text | `prepare_documents` | CC0-1.0 | yes |
| `ref_icd10_cm.parquet` | 16 ICD-10-CM codes with description and billable flag | Hand-written code list | CC0-1.0 | yes |
| `ref_cpt_hcpcs.parquet` | 25 CPT and HCPCS codes with description and code system | Hand-written code list | CC0-1.0 | yes |
| `ref_carc.parquet` | 22 CARC codes with description, root cause group, cycle stage, controllability, default action, appealable and is_denial | Hand-written from public CARC numbering | CC0-1.0 | yes |
| `document_extractions.parquet` | Per-document document type and the four confidence signals | `extract_documents` | CC0-1.0 | yes |
| `extracted_identifiers.parquet` | The identifiers extracted per document with their confidence | `extract_documents` | CC0-1.0 | yes |
| `validated_codes.parquet` | Each extracted code classified (ICD-10-CM, CPT, HCPCS) and validated (valid, invalid, non_billable) | `validate_codes` | CC0-1.0 | yes |
| `document_code_summary.parquet` | Per-document code totals and validation counts | `validate_codes` | CC0-1.0 | yes |
| `document_scores.parquet` | Blended confidence, auto_verified or pending_review status, and reasons | `score_documents` | CC0-1.0 | yes |
| `review_queue.parquet` | The pending documents with the reasons they need a reviewer | `score_documents` | CC0-1.0 | yes |
| `claim_lines.parquet` | 36 synthetic claim lines across five fictional payers | Seeded generator | CC0-1.0 | yes |
| `remit_adjudications.parquet` | First and second adjudication passes (paid or denied with CARC) | Seeded generator | CC0-1.0 | yes |
| `denial_appeals.parquet` | Appeal levels with outcome and recovered amount | Seeded generator | CC0-1.0 | yes |
| `denial_facts.parquet` | One row per claim line with resolution status, CARC, root cause and money | `build_denial_facts` | CC0-1.0 | yes |
| `denial_by_payer.parquet` | Claim lines, denied lines, denied amount and denial rate per payer | `denial_summary` | CC0-1.0 | yes |
| `denial_by_reason.parquet` | Denied lines, denied amount and share per CARC reason | `denial_summary` | CC0-1.0 | yes |
| `denial_by_service_line.parquet` | Denial rate and denied amount per service line | `denial_summary` | CC0-1.0 | yes |
| `denial_trend.parquet` | Denial rate per remit month and payer | `denial_summary` | CC0-1.0 | yes |
| `document_summary.parquet` | Documents auto-verified against pending review | `document_summary` | CC0-1.0 | yes |
| `code_status_summary.parquet` | Validated codes by code system and status | `document_summary` | CC0-1.0 | yes |

The code numbers are real ICD-10-CM, CPT/HCPCS and CARC codes; descriptions are short
paraphrases written for this repository. The payers are invented (Veridane, Solvara,
Kestrel, Oakhollow, Silver Harbor). Four documents deliberately carry a problem that
routes them to review: a non-billable parent diagnosis code (doc_06), an invalid
diagnosis code (doc_07), a missing member ID (doc_08) and low-confidence extraction
(doc_09).

The original accelerator's synthetic data generators and reference content are under
the Databricks licence; this repository ships its own documents, reference tables and
claim feed instead.
