-- How validated codes distribute over code system and validation status.
SELECT code_system,
       status,
       count(*) AS codes,
       round(count(*) / (SELECT count(*) FROM validated_codes), 4) AS share
FROM validated_codes
GROUP BY code_system, status
ORDER BY code_system, status
