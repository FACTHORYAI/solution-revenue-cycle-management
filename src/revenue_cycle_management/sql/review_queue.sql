-- The documents that were not auto-verified, with the reasons they need a reviewer.
SELECT document_id,
       document_path,
       document_type,
       overall_confidence,
       reasons
FROM document_scores
WHERE status = 'pending_review'
ORDER BY document_id
