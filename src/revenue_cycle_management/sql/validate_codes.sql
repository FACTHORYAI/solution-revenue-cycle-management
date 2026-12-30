-- Code-set grounding: every code-shaped value in a code field is classified by
-- shape and validated against the reference sets (valid, invalid or non-billable).
WITH code_fields AS (
    SELECT document_id,
           document_path,
           lower(trim(field_name)) AS field_name,
           field_value
    FROM extracted_identifiers
    WHERE lower(field_name) LIKE '%icd%'
       OR lower(field_name) LIKE '%diagnosis%'
       OR lower(field_name) LIKE '%dx%'
       OR lower(field_name) LIKE '%cpt%'
       OR lower(field_name) LIKE '%procedure%'
       OR lower(field_name) LIKE '%hcpcs%'
),
parts AS (
    SELECT document_id,
           document_path,
           field_name,
           upper(trim(part)) AS code
    FROM code_fields,
         UNNEST(string_split(regexp_replace(field_value, ';', ','), ',')) AS t(part)
    WHERE trim(part) <> ''
),
classified AS (
    SELECT document_id,
           document_path,
           field_name,
           code,
           CASE
               WHEN regexp_matches(code, '^[A-Z][0-9][0-9A-Z]([.][0-9A-Z]{1,4})?$') THEN 'icd10_cm'
               WHEN regexp_matches(code, '^[0-9]{5}$') THEN 'cpt'
               WHEN regexp_matches(code, '^[A-Z][0-9]{4}$') THEN 'hcpcs'
               ELSE 'unknown'
           END AS code_system
    FROM parts
)
SELECT c.document_id,
       c.document_path,
       c.field_name,
       c.code AS raw_value,
       c.code,
       c.code_system,
       CASE
           WHEN c.code_system = 'icd10_cm' THEN
               CASE
                   WHEN i.code IS NULL THEN 'invalid'
                   WHEN NOT i.billable THEN 'non_billable'
                   ELSE 'valid'
               END
           WHEN c.code_system IN ('cpt', 'hcpcs') THEN
               CASE WHEN p.code IS NULL THEN 'invalid' ELSE 'valid' END
           ELSE 'invalid'
       END AS status,
       coalesce(i.description, p.description, '') AS description
FROM classified AS c
LEFT JOIN ref_icd10_cm AS i
    ON c.code_system = 'icd10_cm' AND i.code = c.code
LEFT JOIN ref_cpt_hcpcs AS p
    ON c.code_system IN ('cpt', 'hcpcs') AND p.code = c.code
ORDER BY c.document_id, c.field_name, c.code
