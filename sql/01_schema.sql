-- raw: exactly what arrived. core: cleaned and typed. analysis: views that answer questions.
DROP SCHEMA IF EXISTS raw, core, analysis CASCADE;
CREATE SCHEMA raw;
CREATE SCHEMA core;
CREATE SCHEMA analysis;

-- Complaints land as text, so a bad value is caught in cleaning instead of failing the load.
CREATE TABLE raw.complaints (
    complaint_id text, customer_id text, received_date text, product text, label text,
    process_recorded text, channel text, severity text, clock_type text,
    contacts_first_3bd text, contacts_total text, escalated_date text, closed_date text,
    upheld text, redress_gbp text, satisfaction text, fos_referred_date text,
    fos_decided_date text, fos_overturned text
);
CREATE TABLE raw.refunds (
    refund_id text, customer_id int, product text, requested_date date, amount_gbp numeric(10,2),
    route text, service_site text, completed_date date, fraud_loss_gbp numeric(10,2)
);
CREATE TABLE raw.customers (
    customer_id int, segment text, tenure_years numeric(5,1), vulnerable boolean, uses_app boolean
);
CREATE TABLE raw.accounts (month date, product text, accounts int);
CREATE TABLE raw.processes (process text, business_unit text);
CREATE TABLE raw.change_log (change_date date, area text, description text);
CREATE TABLE raw.bank_holidays (holiday date);
