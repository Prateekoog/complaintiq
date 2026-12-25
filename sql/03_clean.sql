-- Business-day calendar. bd_index counts business days so far, so
-- "15 business days after receipt" becomes simple addition.
CREATE TABLE core.calendar AS
SELECT d::date AS day,
       is_bd   AS is_business_day,
       SUM(is_bd::int) OVER (ORDER BY d)::int AS bd_index
FROM (
    SELECT d, EXTRACT(isodow FROM d) < 6
              AND d::date NOT IN (SELECT holiday FROM raw.bank_holidays) AS is_bd
    FROM generate_series('2024-01-01'::date, '2026-12-31'::date, interval '1 day') AS d
) s;
ALTER TABLE core.calendar ADD PRIMARY KEY (day);
CREATE INDEX ON core.calendar (bd_index) WHERE is_business_day;

CREATE TABLE core.customers AS SELECT * FROM raw.customers;
ALTER TABLE core.customers ADD PRIMARY KEY (customer_id);

CREATE TABLE core.refunds AS
SELECT r.*,
       done.bd_index - asked.bd_index AS processing_days
FROM raw.refunds r
JOIN core.calendar asked ON asked.day = r.requested_date
LEFT JOIN core.calendar done ON done.day = r.completed_date;
ALTER TABLE core.refunds ADD PRIMARY KEY (refund_id);
CREATE INDEX ON core.refunds (customer_id, requested_date);

-- One row per complaint, standard names, impossible dates blanked and flagged.
CREATE TABLE core.complaints AS
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY complaint_id ORDER BY received_date) AS copy_no
    FROM raw.complaints
), typed AS (
    SELECT complaint_id,
           customer_id::int,
           received_date::date AS received_date,
           CASE product WHEN 'Curr Acct' THEN 'Current account'
                        WHEN 'CreditCard' THEN 'Credit card'
                        ELSE product END AS product,
           label,
           COALESCE(process_recorded, 'Not recorded') AS process_recorded,
           INITCAP(TRIM(channel)) AS channel,
           severity,
           clock_type,
           contacts_first_3bd::int,
           contacts_total::int,
           escalated_date::date,
           CASE WHEN closed_date::date >= received_date::date THEN closed_date::date END AS closed_date,
           closed_date::date < received_date::date AS had_impossible_date,
           upheld::boolean,
           redress_gbp::numeric(10,2),
           satisfaction::numeric::int AS satisfaction,
           fos_referred_date::date,
           fos_decided_date::date,
           fos_overturned::boolean
    FROM ranked
    WHERE copy_no = 1
)
SELECT t.*,
       CASE WHEN t.clock_type = '15 business days' THEN due15.day
            ELSE t.received_date + 56 END AS due_date,
       day3.day AS third_business_day,
       -- Known at receipt, so safe to use in a later prediction model.
       COUNT(*) OVER (PARTITION BY t.customer_id ORDER BY t.received_date
                      RANGE BETWEEN interval '12 months' PRECEDING AND interval '1 day' PRECEDING
                     )::int AS previous_complaints_12m
FROM typed t
JOIN core.calendar r ON r.day = t.received_date
JOIN core.calendar due15 ON due15.is_business_day AND due15.bd_index = r.bd_index + 15
JOIN core.calendar day3  ON day3.is_business_day  AND day3.bd_index  = r.bd_index + 3;
ALTER TABLE core.complaints ADD PRIMARY KEY (complaint_id);
CREATE INDEX ON core.complaints (received_date);

CREATE TABLE core.settings AS SELECT DATE '2026-06-30' AS extract_date;
ANALYZE;
