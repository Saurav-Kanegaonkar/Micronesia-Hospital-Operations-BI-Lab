-- SQLite metric layer and validation checks for the synthetic hospital BI lab.
-- The data is intentionally PHI-safe: synthetic patient keys only, no names,
-- dates of birth, addresses, phone numbers, notes, or real GRMC records.

DROP VIEW IF EXISTS v_department_monthly_operations;
CREATE VIEW v_department_monthly_operations AS
SELECT
  substr(e.admit_date, 1, 7) AS month,
  e.department_id,
  d.department,
  d.service_line,
  COUNT(*) AS encounters,
  ROUND(AVG(e.length_of_stay_days), 2) AS avg_los_days,
  ROUND(AVG(e.readmitted_30d) * 100, 1) AS readmission_rate_pct,
  ROUND(AVG(e.case_cost_usd), 2) AS avg_case_cost_usd
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
GROUP BY 1, 2, 3, 4;

DROP VIEW IF EXISTS v_bed_occupancy;
CREATE VIEW v_bed_occupancy AS
SELECT
  substr(census_date, 1, 7) AS month,
  department_id,
  ROUND(AVG(CAST(occupied_beds AS REAL) / NULLIF(bed_capacity, 0)) * 100, 1) AS occupancy_rate_pct,
  SUM(admissions) AS admissions,
  SUM(discharges) AS discharges,
  ROUND(SUM(staffed_nurse_hours), 1) AS staffed_nurse_hours
FROM daily_census
GROUP BY 1, 2;

DROP VIEW IF EXISTS v_access_flow;
CREATE VIEW v_access_flow AS
SELECT
  substr(scheduled_date, 1, 7) AS month,
  department_id,
  referral_origin,
  COUNT(*) AS scheduled_visits,
  ROUND(AVG(CASE WHEN visit_status = 'No Show' THEN 1.0 ELSE 0.0 END) * 100, 1) AS no_show_rate_pct,
  ROUND(AVG(converted_to_encounter) * 100, 1) AS intake_conversion_pct,
  ROUND(AVG(lead_time_days), 1) AS avg_lead_time_days
FROM appointments
GROUP BY 1, 2, 3;

DROP VIEW IF EXISTS v_revenue_cycle;
CREATE VIEW v_revenue_cycle AS
SELECT
  claim_month AS month,
  payer_type,
  department_id,
  COUNT(*) AS claims,
  ROUND(SUM(billed_amount_usd), 2) AS billed_amount_usd,
  ROUND(SUM(paid_amount_usd), 2) AS paid_amount_usd,
  ROUND(AVG(denied_flag) * 100, 1) AS denial_rate_pct,
  ROUND(AVG(days_to_first_bill), 1) AS avg_days_to_first_bill,
  ROUND(AVG(CASE WHEN days_to_payment IS NOT NULL THEN days_to_payment END), 1) AS avg_days_to_payment
FROM claims
GROUP BY 1, 2, 3;

DROP VIEW IF EXISTS v_bi_enablement;
CREATE VIEW v_bi_enablement AS
SELECT
  request_month AS month,
  stakeholder_team,
  request_type,
  COUNT(*) AS request_count,
  ROUND(AVG(turnaround_days), 1) AS avg_turnaround_days,
  ROUND(AVG(self_serve_adoption_rate) * 100, 1) AS avg_self_serve_adoption_pct,
  ROUND(AVG(training_completed_flag) * 100, 1) AS training_completion_pct
FROM bi_requests
GROUP BY 1, 2, 3;

-- Data quality checks. Any nonzero issue_count deserves review before BI publish.
SELECT 'encounters_missing_department' AS check_name, COUNT(*) AS issue_count
FROM encounters e
LEFT JOIN departments d ON d.department_id = e.department_id
WHERE d.department_id IS NULL
UNION ALL
SELECT 'claims_missing_encounter', COUNT(*)
FROM claims c
LEFT JOIN encounters e ON e.encounter_id = c.encounter_id
WHERE e.encounter_id IS NULL
UNION ALL
SELECT 'negative_financial_values', COUNT(*)
FROM claims
WHERE billed_amount_usd < 0 OR paid_amount_usd < 0
UNION ALL
SELECT 'invalid_appointment_status', COUNT(*)
FROM appointments
WHERE visit_status NOT IN ('Completed', 'Cancelled', 'No Show')
UNION ALL
SELECT 'occupancy_above_110_pct', COUNT(*)
FROM daily_census
WHERE bed_capacity > 0 AND CAST(occupied_beds AS REAL) / bed_capacity > 1.10;
