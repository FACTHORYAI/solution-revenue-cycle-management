-- How the documents split between auto-verified and pending review.
SELECT status,
       count(*) AS documents,
       round(count(*) / (SELECT count(*) FROM document_scores), 4) AS share
FROM document_scores
GROUP BY status
ORDER BY status
