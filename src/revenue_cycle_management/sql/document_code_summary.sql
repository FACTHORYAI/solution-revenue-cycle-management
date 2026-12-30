-- Per-document rollup of the code validation: totals, valid, invalid, non-billable.
SELECT document_id,
       document_path,
       count(*) AS codes_total,
       sum(CASE WHEN status = 'valid' THEN 1 ELSE 0 END) AS codes_valid,
       sum(CASE WHEN status = 'invalid' THEN 1 ELSE 0 END) AS codes_invalid,
       sum(CASE WHEN status = 'non_billable' THEN 1 ELSE 0 END) AS codes_non_billable
FROM validated_codes
GROUP BY document_id, document_path
ORDER BY document_id
