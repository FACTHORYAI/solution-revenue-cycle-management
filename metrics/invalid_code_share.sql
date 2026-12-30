-- Share of validated diagnosis and procedure codes that are invalid.
SELECT CAST(SUM(CASE WHEN status = 'invalid' THEN codes ELSE 0 END) AS DOUBLE)
       / (SELECT sum(codes) FROM code_status_summary) AS invalid_code_share
FROM code_status_summary
