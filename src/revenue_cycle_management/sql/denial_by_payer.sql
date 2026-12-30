-- Denials by payer: claim lines, initially denied lines, denied amount and rate.
SELECT payer,
       count(*) AS lines,
       sum(CASE WHEN is_initially_denied THEN 1 ELSE 0 END) AS denied_lines,
       sum(denied_amount) AS denied_amount,
       round(avg(CASE WHEN is_initially_denied THEN 1.0 ELSE 0.0 END), 4) AS denial_rate
FROM denial_facts
GROUP BY payer
ORDER BY denial_rate DESC, payer
