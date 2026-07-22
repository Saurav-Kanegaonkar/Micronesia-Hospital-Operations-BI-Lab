# Project Discovery Brief

## JD Pain Point

Guam Regional Medical City needs a Senior Data Analyst who can work independently with confidential healthcare data, build SQL/database views, support BI reporting, train end users, and turn complex operational signals into strategic recommendations for non-technical stakeholders.

## Stakeholder Workflow

The likely workflow spans the Data Analytics Department, executives, nursing and department leaders, revenue cycle, patient access, quality, and BI end users. These stakeholders need trusted definitions for patient throughput, bed occupancy, access loss, denial pressure, BI request turnaround, and self-serve reporting adoption.

## Decision Being Supported

The artifact supports an operating-review decision: which metric views should become governed reporting assets, which process-improvement opportunities should be prioritized, and where end-user training can reduce repeat ad hoc reporting load.

## Data-Generating Process

The project creates synthetic source-style tables for daily census, encounters, appointments, claims, BI requests, and departments. The synthetic process intentionally models common hospital BI patterns such as longer referral lead times, payer-specific denial risk, inpatient length-of-stay variation, occupancy pressure, and adoption differences by stakeholder team.

## Public/Synthetic Data Choice

Synthetic data is the right choice because the JD explicitly references large volumes of Protected Health Information. A portfolio artifact should demonstrate healthcare BI logic without touching PHI, claiming access to confidential hospital records, or implying real Guam Regional Medical City operating results.

## Assumptions

- Regional referral origin is modeled as a planning dimension because GRMC serves Guam and broader Micronesian healthcare needs.
- Metrics are designed for BI governance and process improvement, not clinical judgment.
- Readmission and quality flags are synthetic demonstration fields, not validated clinical outcomes.

## Artifact Alternatives Considered

- A full web BI dashboard was rejected because the strongest JD signal is SQL/database-view discipline, source-style data handling, reproducibility, and stakeholder recommendations rather than frontend engineering.
- A predictive model was rejected as the primary artifact because the JD lists modeling only as a plus, while BI views, SQL, visualization, and process improvement are core.
- A written memo alone was rejected because the role requires hands-on data manipulation and BI methodology.

## Selected Format

A Tier 2 hospital operations BI quality lab is the strongest fit: it shows synthetic PHI-safe data design, SQL metric views, QA checks, BI-style rendered evidence, and executive recommendations that Saurav can explain in an interview.
