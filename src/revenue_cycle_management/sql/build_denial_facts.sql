-- Denial facts: one row per claim line, with the first adjudication (the initial
-- denial), its resolution as of the feed, the RCA attributes and the money.
WITH first_remit AS (
    SELECT claim_id,
           line_number,
           outcome,
           group_code,
           carc_code,
           rarc_code,
           remit_date,
           paid_amount
    FROM remit_adjudications
    WHERE submission_seq = 1
),
second_remit AS (
    SELECT claim_id,
           line_number,
           outcome,
           paid_amount
    FROM remit_adjudications
    WHERE submission_seq = 2
),
appeals AS (
    SELECT claim_id,
           line_number,
           count(*) AS appeal_levels,
           max(CASE WHEN appeal_outcome = 'overturned' THEN 1 ELSE 0 END) AS overturned,
           max(CASE WHEN appeal_outcome = 'pending' THEN 1 ELSE 0 END) AS pending_appeals,
           sum(CASE WHEN appeal_outcome = 'overturned' THEN recovered_amount ELSE 0 END)
               AS recovered_amount
    FROM denial_appeals
    GROUP BY claim_id, line_number
),
resolved AS (
    SELECT l.*,
           f.outcome AS first_outcome,
           f.group_code AS first_group_code,
           f.carc_code AS first_carc_code,
           f.rarc_code AS first_rarc_code,
           f.remit_date AS first_remit_date,
           f.paid_amount AS first_paid_amount,
           s.outcome AS second_outcome,
           s.paid_amount AS second_paid_amount,
           coalesce(a.appeal_levels, 0) AS appeal_levels,
           coalesce(a.overturned, 0) AS overturned,
           coalesce(a.pending_appeals, 0) AS pending_appeals,
           coalesce(a.recovered_amount, 0) AS recovered_amount
    FROM claim_lines AS l
    LEFT JOIN first_remit AS f
        ON f.claim_id = l.claim_id AND f.line_number = l.line_number
    LEFT JOIN second_remit AS s
        ON s.claim_id = l.claim_id AND s.line_number = l.line_number
    LEFT JOIN appeals AS a
        ON a.claim_id = l.claim_id AND a.line_number = l.line_number
),
statused AS (
    SELECT r.*,
           CASE
               WHEN r.first_remit_date IS NULL THEN 'pending_adjudication'
               WHEN r.first_outcome = 'paid' THEN 'paid_first_pass'
               WHEN r.ar_action = 'void' THEN 'voided_duplicate'
               WHEN r.second_outcome = 'paid' THEN 'paid_after_correction'
               WHEN r.overturned = 1 THEN 'overturned_on_appeal'
               WHEN r.ar_action = 'write_off' THEN 'written_off'
               WHEN r.ar_action = 'transfer_to_patient' THEN 'transferred_to_patient'
               WHEN r.pending_appeals > 0 THEN 'open_appeal'
               WHEN r.second_submit_date IS NOT NULL THEN 'open_correction'
               ELSE 'open_denial'
           END AS final_status
    FROM resolved AS r
)
SELECT s.claim_id,
       s.line_number,
       s.payer,
       s.plan_type,
       s.service_line,
       s.department,
       s.cpt_code,
       s.primary_dx_code,
       s.service_date,
       s.first_remit_date,
       CAST(date_trunc('month', s.first_remit_date) AS DATE) AS remit_month,
       s.billed_amount,
       s.expected_payment_amount,
       CASE
           WHEN s.final_status = 'paid_first_pass' THEN coalesce(s.first_paid_amount, 0.0)
           WHEN s.final_status = 'paid_after_correction'
               THEN coalesce(s.second_paid_amount, s.expected_payment_amount)
           WHEN s.final_status = 'overturned_on_appeal' THEN s.recovered_amount
           ELSE 0.0
       END AS paid_amount,
       CASE
           WHEN s.first_outcome = 'denied' AND s.final_status <> 'voided_duplicate'
               THEN s.expected_payment_amount
           ELSE 0.0
       END AS denied_amount,
       s.recovered_amount,
       s.final_status,
       s.first_outcome = 'denied' AS is_initially_denied,
       s.first_group_code AS group_code,
       s.first_carc_code AS carc_code,
       coalesce(c.description, '') AS carc_description,
       coalesce(c.denial_category, '') AS denial_category,
       coalesce(c.root_cause_group, '') AS root_cause_group,
       coalesce(c.cycle_stage, '') AS cycle_stage,
       coalesce(c.controllability, '') AS controllability,
       coalesce(c.default_action, '') AS default_action,
       coalesce(c.appealable, false) AS appealable
FROM statused AS s
LEFT JOIN ref_carc AS c
    ON c.code = s.first_carc_code
ORDER BY s.claim_id, s.line_number
