-- Document scoring: blend four confidence signals, auto-verify the confident and
-- clean documents, and route the rest to review with the reasons recorded.
WITH member_ids AS (
    SELECT DISTINCT document_id
    FROM extracted_identifiers
    WHERE lower(trim(field_name)) = 'member_id'
      AND trim(field_value) <> ''
),
scored AS (
    SELECT e.document_id,
           e.document_path,
           e.document_type,
           e.extraction_confidence,
           e.classification_confidence,
           e.parsing_confidence,
           e.completeness,
           round(
               0.50 * e.extraction_confidence
               + 0.20 * e.classification_confidence
               + 0.15 * e.parsing_confidence
               + 0.15 * e.completeness,
               4
           ) AS overall_confidence,
           coalesce(s.codes_invalid, 0) AS codes_invalid,
           coalesce(s.codes_non_billable, 0) AS codes_non_billable,
           m.document_id IS NOT NULL AS has_member_id
    FROM document_extractions AS e
    LEFT JOIN document_code_summary AS s
        ON s.document_id = e.document_id
    LEFT JOIN member_ids AS m
        ON m.document_id = e.document_id
),
judged AS (
    SELECT *,
           CASE
               WHEN overall_confidence >= $auto_verify_threshold
                    AND codes_invalid = 0
                    AND codes_non_billable = 0
                    AND has_member_id
               THEN 'auto_verified'
               ELSE 'pending_review'
           END AS status
    FROM scored
)
SELECT document_id,
       document_path,
       document_type,
       extraction_confidence,
       classification_confidence,
       parsing_confidence,
       completeness,
       overall_confidence,
       status,
       list_filter(
           [
               CASE WHEN overall_confidence < $auto_verify_threshold THEN 'low_confidence' END,
               CASE WHEN codes_invalid > 0 THEN 'invalid_code' END,
               CASE WHEN codes_non_billable > 0 THEN 'non_billable_code' END,
               CASE WHEN NOT has_member_id THEN 'missing_member_id' END
           ],
           lambda x: x IS NOT NULL
       ) AS reasons
FROM judged
ORDER BY document_id
