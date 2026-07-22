# Micronesia Hospital Operations BI Lab

## Motivation

Regional hospital analytics teams need metrics that are trusted before they are visually polished. When capacity, access, quality, revenue-cycle, and BI adoption signals live in disconnected extracts, leaders can spend more time debating definitions than improving operations.

## What This Project Is

This project is a PHI-safe hospital operations BI quality lab. It creates synthetic source-style data, loads it into SQLite, defines governed SQL views, runs data quality checks, generates executive-ready evidence, and translates the findings into operational recommendations.

It is designed for a healthcare Data Analytics Department workflow: confidential-data discipline, relational database views, BI methodology, end-user enablement, and non-technical stakeholder communication.

## Why This Problem Matters

Hospital operating decisions often depend on linked signals:

- throughput and length of stay affect bed availability;
- referral lead time and no-shows affect patient access;
- payer and department denial patterns affect revenue-cycle health;
- BI request turnaround affects whether teams adopt governed reporting or keep asking for one-off extracts.

The point of this lab is to show how those signals can be modeled honestly without using real patient data.

## Data Or Evidence Used

All data is synthetic and PHI-safe. The repository does not contain real Guam Regional Medical City records, patient data, claims, outcomes, staffing, reimbursement, or PHI.

Generated source-style tables:

- `departments.csv`
- `daily_census.csv`
- `encounters.csv`
- `appointments.csv`
- `claims.csv`
- `bi_requests.csv`

## How The Project Works

1. `scripts/generate_synthetic_data.py` creates source-style CSVs under `data/`.
2. `scripts/run_analysis.py` loads those CSVs into SQLite.
3. `analysis/sql_checks.sql` creates metric views and executes validation checks.
4. The analysis script writes summary CSVs, a SQLite database, `metrics_summary.json`, `analysis/executive_findings.md`, and rendered evidence images.

## Outputs Or Views

The SQL metric layer includes:

- department monthly operations;
- bed occupancy;
- patient access flow;
- revenue-cycle health;
- BI enablement and training adoption;
- data quality checks for referential integrity, invalid statuses, financial values, and occupancy outliers.

## Rendered Evidence

![Throughput LOS and occupancy trend](docs/images/throughput_los_occupancy.png)

This view pairs length of stay with bed occupancy so department leaders can see where throughput pressure and constrained capacity move together.

![Revenue-cycle denial pressure](docs/images/revenue_cycle_denial_pressure.png)

This view ranks payer groups by denial pressure and gives revenue-cycle stakeholders a starting point for billing-review training and workflow checks.

![Access flow referral risk](docs/images/access_flow_referral_risk.png)

This view connects referral-origin lead time to no-show pressure, helping access teams target reminders, scheduling rules, and capacity release workflows.

## What The Analysis Says

The synthetic analysis shows four linked operating themes:

- throughput pressure needs department-level review rather than one blended hospital average;
- referral-origin workflow matters for access and avoidable unused capacity;
- denial risk varies enough by payer group to justify focused revenue-cycle QA;
- BI enablement should be measured as an operating system, using turnaround, adoption, and training completion.

See `analysis/executive_findings.md` for the generated readout.

## Recommendations

- Publish the SQL views as a governed metric layer before expanding visual reporting.
- Prioritize denial-review training for payer and department combinations above the blended denial baseline.
- Pair longer referral lead-time segments with scheduling reminders and capacity release rules.
- Convert repeat ad hoc reporting requests into maintained BI views, then track request turnaround and self-serve adoption monthly.

## Repository Structure

```text
.
├── README.md
├── STATUS.md
├── data/
├── data_dictionary.md
├── analysis/
│   ├── analysis_plan.md
│   ├── executive_findings.md
│   ├── sql_checks.sql
│   └── outputs/
├── docs/images/
├── scripts/
└── requirements.txt
```

## How To Run Or Inspect

```bash
python3 -m pip install -r requirements.txt
python3 scripts/generate_synthetic_data.py
python3 scripts/run_analysis.py
```

To inspect the SQL layer directly:

```bash
sqlite3 analysis/outputs/hospital_operations_bi_lab.sqlite ".tables"
sqlite3 analysis/outputs/hospital_operations_bi_lab.sqlite "SELECT * FROM v_revenue_cycle LIMIT 5;"
```

## Caveats And Limitations

- The data is synthetic and intended for BI workflow demonstration only.
- The metrics are not clinical guidance and do not represent real hospital performance.
- The SQLite implementation is a portable portfolio version of a metric layer that would normally live in an enterprise warehouse.
- Predictive modeling is intentionally out of scope because the JD emphasizes SQL, BI views, process improvement, and stakeholder enablement first.
