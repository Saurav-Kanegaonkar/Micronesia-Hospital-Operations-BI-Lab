# Analysis Plan

## Objective

Build a PHI-safe hospital operations BI lab that demonstrates how a Senior Data Analyst can turn confidential source-style data into trusted SQL views, data quality checks, rendered evidence, and stakeholder recommendations.

## Stakeholders

- Executive team: needs a concise view of constrained capacity, access, revenue-cycle health, and BI enablement.
- Nursing and department leaders: need throughput and occupancy signals tied to practical workflow changes.
- Revenue cycle: needs denial-rate, billing-lag, and payment-timing views by payer and department.
- Patient access: needs no-show and lead-time signals by referral origin without exposing patient identities.
- Data Analytics Department: needs reproducible scripts, SQL definitions, and training-ready outputs.

## Source-Style Tables

- `departments.csv`: service-line and bed-capacity reference table.
- `daily_census.csv`: daily occupancy, admissions, discharges, and staffed nurse-hour facts.
- `encounters.csv`: synthetic patient-flow facts with LOS, acuity, payer, referral origin, readmission flag, and cost.
- `appointments.csv`: synthetic access facts for outpatient, imaging, and cardiology visits.
- `claims.csv`: synthetic revenue-cycle facts for billed, paid, denied, first-bill, and payment timing.
- `bi_requests.csv`: synthetic BI request, training, turnaround, and adoption facts.

## EDA Coverage

- Row counts and schema coverage for every CSV.
- Referential checks for departments and encounter-linked claims.
- Distribution checks for length of stay, occupancy, no-show rate, denial rate, and turnaround time.
- Segment coverage by department, payer type, stakeholder team, referral origin, and month.
- Outlier-style checks for occupancy above 110%, negative financial values, and invalid appointment statuses.

## SQL Metric Layer

The `analysis/sql_checks.sql` file defines views for:

- department monthly operations;
- monthly bed occupancy;
- access flow by referral origin;
- revenue-cycle health by payer and department;
- BI enablement by stakeholder team and request type.

## Evidence Outputs

The analysis script writes summary CSVs, a SQLite database, `metrics_summary.json`, and three rendered PNG evidence images under `docs/images/`.

## Decision Supported

The artifact supports a quarterly operating review where leaders decide which metric definitions become governed views, which workflow changes receive operational attention, and which stakeholder teams need end-user training.
