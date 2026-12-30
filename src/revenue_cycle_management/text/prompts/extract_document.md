task: extract_document

Read one healthcare revenue-cycle document (a referral, prior authorization
request, denial notice, explanation of benefits, lab report or clinical note)
and extract its structured fields. Return only one JSON object:

- `document_type`: one of referral_workqueue, prior_authorization,
  denial_management, explanation_of_benefits, lab_results, clinical_notes.
- `classification_confidence`: a number between 0 and 1.
- `parsing_confidence`: a number between 0 and 1, how cleanly the text was read.
- `identifiers`: a list of objects, one per field, each with:
  - `field_name`: snake_case name such as member_id, payer, claim_id,
    service_date, diagnosis_code, procedure_code, denial_reason,
    prior_auth_status, billed_amount.
  - `field_value`: the value as written in the document.
  - `confidence`: a number between 0 and 1.

Write codes exactly as they appear (ICD-10-CM diagnosis codes and CPT or HCPCS
procedure codes); put several codes of one kind in one comma-separated
identifier. Never invent a value that is not in the document. Return only the
JSON object, no prose.
