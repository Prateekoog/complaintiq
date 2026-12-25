-- Dates come from the bank's change log, not from looking at the complaint chart.
CREATE VIEW analysis.key_dates AS
SELECT (SELECT change_date FROM raw.change_log WHERE description LIKE 'Automatic approval limit lowered%') AS limit_cut,
       (SELECT change_date FROM raw.change_log WHERE description LIKE 'Corrective action%') AS limit_restored,
       (SELECT extract_date FROM core.settings) AS extract_date,
       45 AS link_days;

-- Link each complaint to the customer's latest refund request in the previous 45 days.
-- This uses the data trail, not the label or process the handler typed in.
CREATE TABLE analysis.complaint_refund AS
SELECT c.complaint_id, c.received_date, c.label, c.process_recorded, r.refund_id
FROM core.complaints c
CROSS JOIN analysis.key_dates k
LEFT JOIN LATERAL (
    SELECT refund_id FROM core.refunds f
    WHERE f.customer_id = c.customer_id
      AND f.requested_date BETWEEN c.received_date - k.link_days AND c.received_date
    ORDER BY f.requested_date DESC, f.refund_id DESC
    LIMIT 1
) r ON true;

-- One row per refund, including the many that caused no complaint.
CREATE TABLE analysis.refund_outcomes AS
SELECT r.refund_id, r.requested_date, r.amount_gbp, r.route, r.service_site, r.processing_days,
       r.fraud_loss_gbp, u.uses_app, u.vulnerable,
       CASE WHEN r.amount_gbp < 100 THEN 'Under £100'
            WHEN r.amount_gbp < 250 THEN '£100 to £249'
            ELSE '£250 and over' END AS band,
       CASE WHEN r.requested_date < k.limit_cut THEN '1 Before'
            WHEN r.requested_date < k.limit_restored THEN '2 Limit lowered'
            ELSE '3 Limit restored' END AS period,
       (l.refund_id IS NOT NULL)::int AS complained
FROM core.refunds r
CROSS JOIN analysis.key_dates k
JOIN core.customers u USING (customer_id)
LEFT JOIN (SELECT DISTINCT refund_id FROM analysis.complaint_refund WHERE refund_id IS NOT NULL) l USING (refund_id)
WHERE r.requested_date <= k.extract_date - k.link_days;   -- everyone gets the full 45 days to complain

-- Step 1. Where did the increase show up? Same dates a year apart, to remove seasonality.
CREATE VIEW analysis.increase_by_label AS
WITH tagged AS (
    SELECT c.label, (c.refund_id IS NOT NULL) AS refund_linked,
           CASE WHEN c.received_date >= k.limit_cut AND c.received_date < k.limit_restored THEN 'now'
                WHEN c.received_date >= k.limit_cut - interval '1 year'
                 AND c.received_date < k.limit_restored - interval '1 year' THEN 'year_ago' END AS span
    FROM analysis.complaint_refund c CROSS JOIN analysis.key_dates k
)
SELECT label,
       COUNT(*) FILTER (WHERE span = 'year_ago') AS year_ago,
       COUNT(*) FILTER (WHERE span = 'now') AS now,
       COUNT(*) FILTER (WHERE span = 'now') - COUNT(*) FILTER (WHERE span = 'year_ago') AS change,
       COUNT(*) FILTER (WHERE span = 'now' AND refund_linked)
         - COUNT(*) FILTER (WHERE span = 'year_ago' AND refund_linked) AS change_refund_linked
FROM tagged WHERE span IS NOT NULL
GROUP BY label ORDER BY change DESC;

-- What handlers recorded for refund-linked complaints during the problem period.
CREATE VIEW analysis.recorded_process AS
SELECT process_recorded, COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM analysis.complaint_refund c CROSS JOIN analysis.key_dates k
WHERE refund_id IS NOT NULL AND received_date >= limit_cut AND received_date < limit_restored
GROUP BY process_recorded ORDER BY complaints DESC;

-- Step 2. What changed inside the refund process?
CREATE VIEW analysis.refund_process AS
SELECT band, period, COUNT(*) AS refunds,
       ROUND(100.0 * AVG((route = 'Manual review')::int), 1) AS pct_manual,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY processing_days) AS median_days,
       PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY processing_days) AS p90_days,
       ROUND(1000.0 * AVG(complained), 1) AS complaints_per_1000
FROM analysis.refund_outcomes GROUP BY band, period ORDER BY band, period;

-- Step 3. Do slower refunds draw more complaints? (Up to the fix only.)
CREATE VIEW analysis.delay_response AS
SELECT CASE WHEN processing_days <= 3 THEN '01 to 03' WHEN processing_days <= 6 THEN '04 to 06'
            WHEN processing_days <= 9 THEN '07 to 09' WHEN processing_days <= 12 THEN '10 to 12'
            ELSE '13 or more' END AS business_days,
       COUNT(*) AS refunds, ROUND(1000.0 * AVG(complained), 1) AS complaints_per_1000
FROM analysis.refund_outcomes WHERE period <> '3 Limit restored' GROUP BY 1 ORDER BY 1;

-- Step 4. If the limit matters, the rate should jump at exactly £100, and only while it was £100.
CREATE VIEW analysis.amount_step AS
SELECT period, (FLOOR(amount_gbp / 25) * 25)::int AS amount_from,
       COUNT(*) AS refunds, SUM(complained) AS complaints,
       ROUND(1000.0 * AVG(complained), 1) AS complaints_per_1000
FROM analysis.refund_outcomes WHERE amount_gbp < 400
GROUP BY 1, 2 ORDER BY 1, 2;

-- Step 5. Rival explanations, compared like for like.
CREATE VIEW analysis.rival_app AS
SELECT uses_app, period, COUNT(*) AS refunds, SUM(complained) AS complaints,
       ROUND(1000.0 * AVG(complained), 1) AS complaints_per_1000
FROM analysis.refund_outcomes WHERE period <> '3 Limit restored' GROUP BY 1, 2 ORDER BY 1, 2;

CREATE VIEW analysis.rival_site AS
SELECT route, CASE WHEN service_site = 'Partner' THEN 'Partner' ELSE 'In-house' END AS site,
       COUNT(*) AS refunds, SUM(complained) AS complaints,
       ROUND(1000.0 * AVG(complained), 1) AS complaints_per_1000
FROM analysis.refund_outcomes WHERE period = '2 Limit lowered'
GROUP BY GROUPING SETS ((route, 2), (2)) ORDER BY route NULLS FIRST, site;

CREATE VIEW analysis.rival_volume AS
SELECT band, COUNT(*) FILTER (WHERE requested_date >= limit_cut AND requested_date < limit_restored) AS refunds_now,
       COUNT(*) FILTER (WHERE requested_date >= limit_cut - interval '1 year'
                          AND requested_date < limit_restored - interval '1 year') AS refunds_year_ago
FROM analysis.refund_outcomes CROSS JOIN analysis.key_dates GROUP BY band ORDER BY band;
