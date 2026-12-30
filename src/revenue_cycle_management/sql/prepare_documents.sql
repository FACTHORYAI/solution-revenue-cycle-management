-- Documents that carry an identifier, a path and some text.
SELECT document_id,
       document_path,
       text
FROM documents_raw
WHERE document_id IS NOT NULL AND document_id <> ''
  AND document_path IS NOT NULL AND document_path <> ''
  AND text IS NOT NULL AND text <> ''
ORDER BY document_id
