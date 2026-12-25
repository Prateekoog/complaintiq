-- Weekly series for the fix check. Weeks start on Monday, the day both changes went live.
-- Small refunds pulled for a random spot check wait in the same review queue, so the fix
-- helps them too. They are split out to keep the comparison group clean.
CREATE VIEW analysis.refund_weekly AS
SELECT DATE_TRUNC('week', requested_date)::date AS week,
       CASE WHEN band = 'Under £100' AND route = 'Automatic' THEN 'Under £100, automatic'
            WHEN band = 'Under £100' THEN 'Under £100, spot-checked'
            ELSE band END AS band,
       COUNT(*) AS refunds,
       SUM(complained) AS complaints,
       AVG(processing_days)::numeric(6,2) AS mean_days,
       SUM(fraud_loss_gbp) AS fraud_loss,
       SUM(amount_gbp) AS refund_value,
       COUNT(*) FILTER (WHERE vulnerable) AS refunds_vulnerable,
       SUM(complained) FILTER (WHERE vulnerable) AS complaints_vulnerable
FROM analysis.refund_outcomes
GROUP BY 1, 2 ORDER BY 1, 2;
