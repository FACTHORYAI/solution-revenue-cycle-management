"""PyArrow schemas for every table the jobs read or write."""

import pyarrow as pa

DOCUMENTS_RAW = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("text", pa.string()),
    ]
)

DOCUMENTS = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("text", pa.string()),
    ]
)

DOCUMENT_EXTRACTIONS = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("document_type", pa.string()),
        pa.field("classification_confidence", pa.float64()),
        pa.field("parsing_confidence", pa.float64()),
        pa.field("extraction_confidence", pa.float64()),
        pa.field("completeness", pa.float64()),
    ]
)

EXTRACTED_IDENTIFIERS = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("field_name", pa.string()),
        pa.field("field_value", pa.string()),
        pa.field("confidence", pa.float64()),
    ]
)

REJECTED_EXTRACTIONS = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("reason", pa.string()),
        pa.field("model_answer", pa.string()),
    ]
)

VALIDATED_CODES = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("field_name", pa.string()),
        pa.field("raw_value", pa.string()),
        pa.field("code", pa.string()),
        pa.field("code_system", pa.string()),
        pa.field("status", pa.string()),
        pa.field("description", pa.string()),
    ]
)

DOCUMENT_CODE_SUMMARY = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("codes_total", pa.int64()),
        pa.field("codes_valid", pa.int64()),
        pa.field("codes_invalid", pa.int64()),
        pa.field("codes_non_billable", pa.int64()),
    ]
)

DOCUMENT_SCORES = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("document_type", pa.string()),
        pa.field("extraction_confidence", pa.float64()),
        pa.field("classification_confidence", pa.float64()),
        pa.field("parsing_confidence", pa.float64()),
        pa.field("completeness", pa.float64()),
        pa.field("overall_confidence", pa.float64()),
        pa.field("status", pa.string()),
        pa.field("reasons", pa.list_(pa.string())),
    ]
)

REVIEW_QUEUE = pa.schema(
    [
        pa.field("document_id", pa.string()),
        pa.field("document_path", pa.string()),
        pa.field("document_type", pa.string()),
        pa.field("overall_confidence", pa.float64()),
        pa.field("reasons", pa.list_(pa.string())),
    ]
)

CLAIM_LINES = pa.schema(
    [
        pa.field("claim_id", pa.string()),
        pa.field("line_number", pa.int32()),
        pa.field("payer", pa.string()),
        pa.field("plan_type", pa.string()),
        pa.field("service_line", pa.string()),
        pa.field("department", pa.string()),
        pa.field("cpt_code", pa.string()),
        pa.field("primary_dx_code", pa.string()),
        pa.field("service_date", pa.date32()),
        pa.field("billed_amount", pa.float64()),
        pa.field("expected_payment_amount", pa.float64()),
        pa.field("prior_auth_required", pa.bool_()),
        pa.field("prior_auth_status", pa.string()),
        pa.field("ar_action", pa.string()),
        pa.field("second_submit_date", pa.date32()),
        pa.field("second_frequency_code", pa.string()),
    ]
)

REMIT_ADJUDICATIONS = pa.schema(
    [
        pa.field("claim_id", pa.string()),
        pa.field("line_number", pa.int32()),
        pa.field("submission_seq", pa.int32()),
        pa.field("outcome", pa.string()),
        pa.field("group_code", pa.string()),
        pa.field("carc_code", pa.string()),
        pa.field("rarc_code", pa.string()),
        pa.field("remit_date", pa.date32()),
        pa.field("paid_amount", pa.float64()),
        pa.field("denied_amount", pa.float64()),
        pa.field("patient_resp_amount", pa.float64()),
        pa.field("contractual_adjustment_amount", pa.float64()),
    ]
)

DENIAL_APPEALS = pa.schema(
    [
        pa.field("claim_id", pa.string()),
        pa.field("line_number", pa.int32()),
        pa.field("appeal_level", pa.int32()),
        pa.field("filed_date", pa.date32()),
        pa.field("decision_date", pa.date32()),
        pa.field("appeal_outcome", pa.string()),
        pa.field("appealed_amount", pa.float64()),
        pa.field("recovered_amount", pa.float64()),
    ]
)

REF_ICD10_CM = pa.schema(
    [
        pa.field("code", pa.string()),
        pa.field("description", pa.string()),
        pa.field("billable", pa.bool_()),
    ]
)

REF_CPT_HCPCS = pa.schema(
    [
        pa.field("code", pa.string()),
        pa.field("description", pa.string()),
        pa.field("code_system", pa.string()),
    ]
)

REF_CARC = pa.schema(
    [
        pa.field("code", pa.string()),
        pa.field("description", pa.string()),
        pa.field("denial_category", pa.string()),
        pa.field("root_cause_group", pa.string()),
        pa.field("cycle_stage", pa.string()),
        pa.field("controllability", pa.string()),
        pa.field("default_action", pa.string()),
        pa.field("appealable", pa.bool_()),
        pa.field("is_denial", pa.bool_()),
    ]
)

DENIAL_FACTS = pa.schema(
    [
        pa.field("claim_id", pa.string()),
        pa.field("line_number", pa.int32()),
        pa.field("payer", pa.string()),
        pa.field("plan_type", pa.string()),
        pa.field("service_line", pa.string()),
        pa.field("department", pa.string()),
        pa.field("cpt_code", pa.string()),
        pa.field("primary_dx_code", pa.string()),
        pa.field("service_date", pa.date32()),
        pa.field("first_remit_date", pa.date32()),
        pa.field("remit_month", pa.date32()),
        pa.field("billed_amount", pa.float64()),
        pa.field("expected_payment_amount", pa.float64()),
        pa.field("paid_amount", pa.float64()),
        pa.field("denied_amount", pa.float64()),
        pa.field("recovered_amount", pa.float64()),
        pa.field("final_status", pa.string()),
        pa.field("is_initially_denied", pa.bool_()),
        pa.field("group_code", pa.string()),
        pa.field("carc_code", pa.string()),
        pa.field("carc_description", pa.string()),
        pa.field("denial_category", pa.string()),
        pa.field("root_cause_group", pa.string()),
        pa.field("cycle_stage", pa.string()),
        pa.field("controllability", pa.string()),
        pa.field("default_action", pa.string()),
        pa.field("appealable", pa.bool_()),
    ]
)

DENIAL_BY_PAYER = pa.schema(
    [
        pa.field("payer", pa.string()),
        pa.field("lines", pa.int64()),
        pa.field("denied_lines", pa.int64()),
        pa.field("denied_amount", pa.float64()),
        pa.field("denial_rate", pa.float64()),
    ]
)

DENIAL_BY_REASON = pa.schema(
    [
        pa.field("carc_code", pa.string()),
        pa.field("carc_description", pa.string()),
        pa.field("root_cause_group", pa.string()),
        pa.field("lines", pa.int64()),
        pa.field("denied_amount", pa.float64()),
        pa.field("share", pa.float64()),
    ]
)

DENIAL_BY_SERVICE_LINE = pa.schema(
    [
        pa.field("service_line", pa.string()),
        pa.field("lines", pa.int64()),
        pa.field("denied_lines", pa.int64()),
        pa.field("denial_rate", pa.float64()),
        pa.field("denied_amount", pa.float64()),
    ]
)

DENIAL_TREND = pa.schema(
    [
        pa.field("remit_month", pa.date32()),
        pa.field("payer", pa.string()),
        pa.field("lines", pa.int64()),
        pa.field("denied_lines", pa.int64()),
        pa.field("denial_rate", pa.float64()),
    ]
)

DOCUMENT_SUMMARY = pa.schema(
    [
        pa.field("status", pa.string()),
        pa.field("documents", pa.int64()),
        pa.field("share", pa.float64()),
    ]
)

CODE_STATUS_SUMMARY = pa.schema(
    [
        pa.field("code_system", pa.string()),
        pa.field("status", pa.string()),
        pa.field("codes", pa.int64()),
        pa.field("share", pa.float64()),
    ]
)
