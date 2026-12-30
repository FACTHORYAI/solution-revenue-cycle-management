-- Share of initially denied claim lines across the claims feed.
SELECT round(
           CAST(SUM(CASE WHEN is_initially_denied THEN 1 ELSE 0 END) AS DOUBLE) / count(*),
           4
       ) AS denial_rate
FROM denial_facts
