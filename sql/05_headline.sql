-- The standard regulatory-style view: how many, how fast, how many upheld.
CREATE VIEW analysis.headline AS
WITH timed AS (
    SELECT c.*,
           TO_CHAR(received_date, 'YYYY') || ' H' || CEIL(EXTRACT(month FROM received_date) / 6)::int AS half_year,
           closed_date <= third_business_day AS within_3bd,
           closed_date <= received_date + 56 AS within_8w,
           -- A referral can arrive 6 months after closure, so recent complaints are "not yet", not "no".
           received_date <= extract_date - 240 AS referral_mature
    FROM core.complaints c, core.settings
), accounts AS (
    SELECT TO_CHAR(month, 'YYYY') || ' H' || CEIL(EXTRACT(month FROM month) / 6)::int AS half_year,
           SUM(accounts) / COUNT(DISTINCT month) AS avg_accounts
    FROM raw.accounts GROUP BY 1
)
SELECT half_year,
       COUNT(*) AS complaints,
       ROUND(1000.0 * COUNT(*) / MAX(avg_accounts), 2) AS per_1000_accounts,
       ROUND(100.0 * AVG(within_3bd::int), 1) AS pct_closed_3bd,
       ROUND(100.0 * AVG((NOT within_3bd AND within_8w)::int), 1) AS pct_3bd_to_8w,
       ROUND(100.0 * AVG((NOT within_8w)::int), 1) AS pct_over_8w,
       ROUND(100.0 * AVG(upheld::int), 1) AS pct_upheld,
       ROUND(100.0 * AVG((escalated_date IS NOT NULL)::int), 1) AS pct_escalated,
       CASE WHEN BOOL_AND(referral_mature)
            THEN ROUND(100.0 * AVG((fos_referred_date IS NOT NULL)::int), 1) END AS pct_referred_fos
FROM timed JOIN accounts USING (half_year)
GROUP BY half_year ORDER BY half_year;

-- Two clocks. A payments case can look fine at 8 weeks and still be late.
CREATE VIEW analysis.deadlines AS
SELECT clock_type,
       COUNT(*) AS closed_complaints,
       ROUND(100.0 * AVG((closed_date <= received_date + 56)::int), 1) AS pct_within_8_weeks,
       ROUND(100.0 * AVG((closed_date <= due_date)::int), 1) AS pct_within_own_deadline,
       COUNT(*) FILTER (WHERE closed_date > due_date AND closed_date <= received_date + 56) AS late_but_hidden_by_8w
FROM core.complaints WHERE closed_date IS NOT NULL
GROUP BY clock_type;
