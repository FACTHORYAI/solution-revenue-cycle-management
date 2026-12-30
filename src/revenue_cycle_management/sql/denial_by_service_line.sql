-- Denials by service line: lines, initially denied lines, denial rate and amount.
SELECT service_line,
       count(*) AS lines,
       sum(CASE WHEN is_initially_denied THEN 1 ELSE 0 END) AS denied_lines,
       round(avg(CASE WHEN is_initially_denied THEN 1.0 ELSE 0.0 END), 4) AS denial_rate,
       sum(denied_amount) AS denied_amount
FROM denial_facts
GROUP BY service_line
ORDER BY denial_rate DESC, service_line
