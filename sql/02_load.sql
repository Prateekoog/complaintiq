-- Run from the project folder, because the paths are relative.
\copy raw.complaints    FROM 'data/raw/complaints.csv'    CSV HEADER
\copy raw.refunds       FROM 'data/raw/refunds.csv'       CSV HEADER
\copy raw.customers     FROM 'data/raw/customers.csv'     CSV HEADER
\copy raw.accounts      FROM 'data/raw/accounts.csv'      CSV HEADER
\copy raw.processes     FROM 'data/raw/processes.csv'     CSV HEADER
\copy raw.change_log    FROM 'data/raw/change_log.csv'    CSV HEADER
\copy raw.bank_holidays FROM 'data/raw/bank_holidays.csv' CSV HEADER
