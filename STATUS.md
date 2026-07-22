# Status

Status: artifact ready

This repository contains a complete, reproducible, PHI-safe hospital operations BI analysis lab.

## Completed

- Synthetic source-style hospital operations data generated across census, encounters, appointments, claims, BI requests, and department reference data.
- SQLite metric views and data quality checks defined in `analysis/sql_checks.sql`.
- Reproducible generation and analysis scripts included under `scripts/`.
- Generated outputs saved under `analysis/outputs/`.
- Rendered evidence images saved under `docs/images/` and embedded in `README.md`.
- Executive findings and recommendations written for stakeholder review.

## Validation Notes

- The project uses synthetic data only and does not claim real Guam Regional Medical City data, PHI, outcomes, reimbursement, staffing, or operations.
- Reproduction command: `python3 scripts/generate_synthetic_data.py && python3 scripts/run_analysis.py`.
