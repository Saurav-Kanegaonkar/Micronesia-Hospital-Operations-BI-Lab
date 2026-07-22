# Executive Findings

This analysis uses synthetic, PHI-safe hospital operations data to model the kind of SQL-backed reporting package a regional medical center analytics team could maintain for operational leaders.

## Findings

- Inpatient throughput needs department-level attention: average length of stay is 3.35 days, and the highest monthly occupancy signal reaches 87.9%.
- Patient access risk is concentrated in referral-origin workflows: the synthetic no-show rate averages 15.7%, with non-Guam referrals showing longer lead times and higher capacity loss.
- Revenue-cycle quality has measurable exception pressure: the blended denial rate is 13.4% across $23,182,719 in synthetic billed charges.
- BI enablement is part of the operating problem, not a side activity: request turnaround averages 7.0 days, and self-serve adoption averages 67.8%.

## Recommendations

- Publish one governed SQL metric layer for throughput, access, revenue-cycle, quality, and BI enablement so department leaders see the same definitions.
- Prioritize denial-review training for payer/department combinations above the blended denial baseline, then monitor first-bill lag and payment timing monthly.
- Create a referral-origin access huddle for longer lead-time segments, pairing scheduling reminders with capacity release rules for high no-show risk.
- Use the BI request log as an adoption backlog: convert repeat ad hoc asks into maintained views and measure turnaround reduction after training.

## Evidence Inventory

- `docs/images/throughput_los_occupancy.png`: LOS and occupancy evidence for throughput prioritization.
- `docs/images/revenue_cycle_denial_pressure.png`: payer denial pressure evidence for revenue-cycle improvement.
- `docs/images/access_flow_referral_risk.png`: referral-origin no-show evidence for access workflow action.

## Non-Claims

The data is fully synthetic and does not represent Guam Regional Medical City operations, patient outcomes, reimbursement, staffing, or PHI.
