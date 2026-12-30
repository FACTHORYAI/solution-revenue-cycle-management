-- Denials by reason (CARC): lines, denied amount and share of all denied lines.
SELECT carc_code,
       max(carc_description) AS carc_description,
       max(root_cause_group) AS root_cause_group,
       count(*) AS lines,
       sum(denied_amount) AS denied_amount,
       round(
           count(*) / (SELECT count(*) FROM denial_facts WHERE is_initially_denied),
           4
       ) AS share
FROM denial_facts
WHERE is_initially_denied
GROUP BY carc_code
ORDER BY lines DESC, carc_code
