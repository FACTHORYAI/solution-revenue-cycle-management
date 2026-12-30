-- Denial trend: denial rate per remit month and payer.
SELECT remit_month,
       payer,
       count(*) AS lines,
       sum(CASE WHEN is_initially_denied THEN 1 ELSE 0 END) AS denied_lines,
       round(avg(CASE WHEN is_initially_denied THEN 1.0 ELSE 0.0 END), 4) AS denial_rate
FROM denial_facts
WHERE remit_month IS NOT NULL
GROUP BY remit_month, payer
ORDER BY remit_month, payer
