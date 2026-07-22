# Data Dictionary

All data is synthetic and PHI-safe. Patient keys are randomly generated identifiers and are not derived from real people, medical records, or Guam Regional Medical City systems.

## departments.csv

| Field | Description |
|---|---|
| department_id | Synthetic department code used for joins. |
| department | Department display name. |
| service_line | Operating service-line grouping. |
| bed_capacity | Synthetic staffed bed capacity where relevant. |

## daily_census.csv

| Field | Description |
|---|---|
| census_date | Daily census date in 2025. |
| department_id | Department code. |
| bed_capacity | Synthetic staffed bed count. |
| occupied_beds | Daily occupied beds. |
| admissions | Daily admissions count. |
| discharges | Daily discharges count. |
| staffed_nurse_hours | Synthetic staffed nursing hours for resource-utilization context. |

## encounters.csv

| Field | Description |
|---|---|
| encounter_id | Synthetic encounter identifier. |
| patient_key | Synthetic anonymous patient key; not a real MRN. |
| admit_date | Synthetic admission date. |
| department_id | Department code. |
| referral_origin | Regional referral origin category. |
| payer_type | Synthetic payer category. |
| acuity_level | Synthetic acuity score from 1 to 5. |
| length_of_stay_days | Synthetic length of stay. |
| discharge_disposition | Synthetic discharge disposition category. |
| readmitted_30d | Synthetic readmission flag for quality-rate demonstration. |
| case_cost_usd | Synthetic case cost. |

## appointments.csv

| Field | Description |
|---|---|
| appointment_id | Synthetic appointment identifier. |
| scheduled_date | Synthetic scheduled visit date. |
| department_id | Department code. |
| referral_origin | Regional referral origin category. |
| payer_type | Synthetic payer category. |
| lead_time_days | Days between scheduling and visit. |
| visit_status | Completed, cancelled, or no-show status. |
| converted_to_encounter | Synthetic flag for access-to-encounter conversion. |

## claims.csv

| Field | Description |
|---|---|
| claim_id | Synthetic claim identifier. |
| encounter_id | Encounter associated with the claim. |
| claim_month | Claim month. |
| payer_type | Synthetic payer category. |
| department_id | Department code. |
| billed_amount_usd | Synthetic billed amount. |
| paid_amount_usd | Synthetic paid amount. |
| denied_flag | Synthetic claim denial flag. |
| denial_reason | Synthetic denial reason when denied. |
| days_to_first_bill | Days from encounter to first bill. |
| days_to_payment | Days to payment when not denied. |

## bi_requests.csv

| Field | Description |
|---|---|
| request_id | Synthetic BI request identifier. |
| request_month | Month of stakeholder request. |
| stakeholder_team | Requesting department or leader group. |
| request_type | Request category. |
| turnaround_days | Days to deliver request. |
| self_serve_adoption_rate | Synthetic adoption rate for maintained BI output. |
| training_completed_flag | Whether end-user training was completed. |
