-- Every check records what it found and what was done about it.
CREATE TABLE core.quality_log AS
SELECT 1 AS check_no, 'Duplicate complaint rows' AS check_name,
       (SELECT COUNT(*) - COUNT(DISTINCT complaint_id) FROM raw.complaints) AS rows_found,
       'Kept one copy' AS action
UNION ALL
SELECT 2, 'Closed before received',
       (SELECT COUNT(*) FROM core.complaints WHERE had_impossible_date),
       'Closing date blanked, row kept, excluded from timing measures'
UNION ALL
SELECT 3, 'Channel written inconsistently',
       (SELECT COUNT(*) FROM raw.complaints WHERE channel <> INITCAP(TRIM(channel))),
       'Standardised'
UNION ALL
SELECT 4, 'Product alias used',
       (SELECT COUNT(*) FROM raw.complaints WHERE product IN ('Curr Acct', 'CreditCard')),
       'Mapped to standard name'
UNION ALL
SELECT 5, 'Process not recorded',
       (SELECT COUNT(*) FROM core.complaints WHERE process_recorded = 'Not recorded'),
       'Left as "Not recorded", never guessed'
UNION ALL
SELECT 6, 'Complaint customer missing from customer table',
       (SELECT COUNT(*) FROM core.complaints c LEFT JOIN core.customers u USING (customer_id)
        WHERE u.customer_id IS NULL),
       'Expected zero'
UNION ALL
SELECT 7, 'Rows lost between raw and core',
       (SELECT COUNT(DISTINCT complaint_id) FROM raw.complaints) - (SELECT COUNT(*) FROM core.complaints),
       'Expected zero'
UNION ALL
SELECT 8, 'Any date after the extract date',
       (SELECT COUNT(*) FROM core.complaints, core.settings
        WHERE GREATEST(received_date, closed_date, escalated_date, fos_referred_date, fos_decided_date)
              > extract_date),
       'Expected zero';

-- Stop the build if a check that must be zero is not.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM core.quality_log WHERE action = 'Expected zero' AND rows_found <> 0) THEN
        RAISE EXCEPTION 'Quality check failed. See core.quality_log.';
    END IF;
END $$;
