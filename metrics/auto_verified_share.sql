-- Share of claims documents that are auto-verified (not sent to review).
SELECT share AS auto_verified_share
FROM document_summary
WHERE status = 'auto_verified'
