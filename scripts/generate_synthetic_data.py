#!/usr/bin/env python3
"""Generate PHI-safe synthetic hospital operations data."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RNG = np.random.default_rng(42)

DEPARTMENTS = [
    {"department_id": "ED", "department": "Emergency Department", "service_line": "Emergency", "bed_capacity": 18},
    {"department_id": "MED", "department": "Medical Surgical", "service_line": "Inpatient", "bed_capacity": 42},
    {"department_id": "ICU", "department": "Intensive Care", "service_line": "Critical Care", "bed_capacity": 12},
    {"department_id": "OPC", "department": "Outpatient Clinic", "service_line": "Ambulatory", "bed_capacity": 0},
    {"department_id": "IMG", "department": "Imaging", "service_line": "Diagnostics", "bed_capacity": 0},
    {"department_id": "CARD", "department": "Cardiology", "service_line": "Specialty", "bed_capacity": 8},
]

PAYER_MIX = ["Commercial", "Medicare", "Medicaid", "Self Pay", "Other"]
REFERRAL_ORIGINS = ["Guam", "CNMI", "Palau", "FSM", "Marshall Islands"]
MONTH_STARTS = pd.date_range("2025-01-01", "2025-12-01", freq="MS")


def month_index(day: pd.Timestamp) -> int:
    return int(day.month) - 1


def write_csv(df: pd.DataFrame, name: str) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_DIR / name, index=False)


def make_departments() -> pd.DataFrame:
    return pd.DataFrame(DEPARTMENTS)


def make_daily_census() -> pd.DataFrame:
    rows = []
    for day in pd.date_range("2025-01-01", "2025-12-31", freq="D"):
        seasonal = 1 + 0.06 * np.sin((day.dayofyear / 365) * 2 * np.pi)
        for dept in DEPARTMENTS:
            capacity = dept["bed_capacity"]
            if capacity == 0:
                continue
            base_occ = {"ED": 0.78, "MED": 0.82, "ICU": 0.74, "CARD": 0.68}[dept["department_id"]]
            occupancy_rate = np.clip(RNG.normal(base_occ * seasonal, 0.08), 0.42, 1.08)
            occupied_beds = int(round(capacity * occupancy_rate))
            admissions = max(0, int(RNG.poisson({"ED": 20, "MED": 10, "ICU": 3, "CARD": 2}[dept["department_id"]])))
            discharges = max(0, int(RNG.poisson(max(1, admissions * RNG.uniform(0.85, 1.08)))))
            rows.append(
                {
                    "census_date": day.date().isoformat(),
                    "department_id": dept["department_id"],
                    "bed_capacity": capacity,
                    "occupied_beds": min(occupied_beds, capacity + 2),
                    "admissions": admissions,
                    "discharges": discharges,
                    "staffed_nurse_hours": round(capacity * RNG.uniform(10.5, 13.2), 1),
                }
            )
    return pd.DataFrame(rows)


def make_encounters() -> pd.DataFrame:
    rows = []
    encounter_count = 2600
    inpatient_depts = ["ED", "MED", "ICU", "CARD"]
    for i in range(encounter_count):
        day = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(RNG.integers(0, 365)))
        dept = RNG.choice(inpatient_depts, p=[0.42, 0.36, 0.12, 0.10])
        base_los = {"ED": 0.35, "MED": 3.7, "ICU": 5.4, "CARD": 2.5}[dept]
        referral = RNG.choice(REFERRAL_ORIGINS, p=[0.68, 0.14, 0.07, 0.08, 0.03])
        island_factor = 1.25 if referral != "Guam" else 1.0
        los_days = max(0.1, RNG.gamma(shape=2.0, scale=base_los / 2) * island_factor)
        quality_risk = 0.06 + (0.04 if dept == "ICU" else 0) + (0.035 if referral != "Guam" else 0)
        readmit = RNG.random() < quality_risk
        rows.append(
            {
                "encounter_id": f"E{i + 1:05d}",
                "patient_key": f"P{RNG.integers(10000, 99999)}",
                "admit_date": day.date().isoformat(),
                "department_id": dept,
                "referral_origin": referral,
                "payer_type": RNG.choice(PAYER_MIX, p=[0.36, 0.24, 0.22, 0.12, 0.06]),
                "acuity_level": int(RNG.choice([1, 2, 3, 4, 5], p=[0.12, 0.28, 0.33, 0.20, 0.07])),
                "length_of_stay_days": round(los_days, 2),
                "discharge_disposition": RNG.choice(["Home", "Transfer", "Skilled Nursing", "Against Medical Advice"], p=[0.76, 0.10, 0.09, 0.05]),
                "readmitted_30d": int(readmit),
                "case_cost_usd": round(float(RNG.normal(3100 + los_days * 1450, 950)), 2),
            }
        )
    return pd.DataFrame(rows)


def make_appointments() -> pd.DataFrame:
    rows = []
    for i in range(2100):
        sched = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(RNG.integers(0, 365)))
        dept = RNG.choice(["OPC", "IMG", "CARD"], p=[0.52, 0.32, 0.16])
        referral = RNG.choice(REFERRAL_ORIGINS, p=[0.72, 0.12, 0.06, 0.07, 0.03])
        lead_time = int(max(0, RNG.normal(12, 7) + (6 if referral != "Guam" else 0)))
        no_show_base = 0.105 + (0.055 if referral != "Guam" else 0) + (0.025 if lead_time > 21 else 0)
        no_show = RNG.random() < no_show_base
        converted = (not no_show) and (RNG.random() < {"OPC": 0.24, "IMG": 0.18, "CARD": 0.32}[dept])
        rows.append(
            {
                "appointment_id": f"A{i + 1:05d}",
                "scheduled_date": sched.date().isoformat(),
                "department_id": dept,
                "referral_origin": referral,
                "payer_type": RNG.choice(PAYER_MIX, p=[0.34, 0.22, 0.25, 0.13, 0.06]),
                "lead_time_days": lead_time,
                "visit_status": "No Show" if no_show else RNG.choice(["Completed", "Cancelled"], p=[0.91, 0.09]),
                "converted_to_encounter": int(converted),
            }
        )
    return pd.DataFrame(rows)


def make_claims(encounters: pd.DataFrame) -> pd.DataFrame:
    rows = []
    sample = encounters.sample(n=2200, random_state=7).reset_index(drop=True)
    for i, enc in sample.iterrows():
        payer = enc["payer_type"]
        billed = max(600, enc["case_cost_usd"] * RNG.uniform(1.25, 1.75))
        denial_prob = {
            "Commercial": 0.075,
            "Medicare": 0.105,
            "Medicaid": 0.13,
            "Self Pay": 0.19,
            "Other": 0.12,
        }[payer]
        if enc["referral_origin"] != "Guam":
            denial_prob += 0.03
        denied = RNG.random() < denial_prob
        paid = 0 if denied else billed * RNG.uniform(0.58, 0.82)
        days_to_first_bill = max(1, int(RNG.normal(5, 3) + (3 if enc["department_id"] == "ICU" else 0)))
        days_to_payment = None if denied else max(8, int(RNG.normal(34, 13) + (8 if payer == "Self Pay" else 0)))
        rows.append(
            {
                "claim_id": f"C{i + 1:05d}",
                "encounter_id": enc["encounter_id"],
                "claim_month": pd.Timestamp(enc["admit_date"]).to_period("M").start_time.date().isoformat(),
                "payer_type": payer,
                "department_id": enc["department_id"],
                "billed_amount_usd": round(float(billed), 2),
                "paid_amount_usd": round(float(paid), 2),
                "denied_flag": int(denied),
                "denial_reason": RNG.choice(["Authorization", "Coding", "Eligibility", "Timely Filing"]) if denied else "",
                "days_to_first_bill": days_to_first_bill,
                "days_to_payment": days_to_payment,
            }
        )
    return pd.DataFrame(rows)


def make_bi_requests() -> pd.DataFrame:
    teams = ["Finance", "Nursing", "Quality", "Access", "Executive", "Revenue Cycle"]
    rows = []
    for i in range(620):
        month = MONTH_STARTS[int(RNG.integers(0, len(MONTH_STARTS)))]
        team = RNG.choice(teams, p=[0.20, 0.20, 0.16, 0.16, 0.10, 0.18])
        request_type = RNG.choice(["New view", "Metric definition", "Ad hoc analysis", "Training", "Data quality"], p=[0.22, 0.18, 0.30, 0.16, 0.14])
        turnaround = max(1, int(RNG.normal(7.5, 3.1) - (1.4 if request_type == "Training" else 0)))
        adoption = np.clip(RNG.normal(0.64, 0.18) + (0.12 if team in ["Executive", "Revenue Cycle"] else 0), 0.05, 0.98)
        rows.append(
            {
                "request_id": f"R{i + 1:04d}",
                "request_month": month.date().isoformat(),
                "stakeholder_team": team,
                "request_type": request_type,
                "turnaround_days": turnaround,
                "self_serve_adoption_rate": round(float(adoption), 3),
                "training_completed_flag": int(RNG.random() < (0.72 if request_type == "Training" else 0.54)),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    departments = make_departments()
    census = make_daily_census()
    encounters = make_encounters()
    appointments = make_appointments()
    claims = make_claims(encounters)
    bi_requests = make_bi_requests()

    write_csv(departments, "departments.csv")
    write_csv(census, "daily_census.csv")
    write_csv(encounters, "encounters.csv")
    write_csv(appointments, "appointments.csv")
    write_csv(claims, "claims.csv")
    write_csv(bi_requests, "bi_requests.csv")

    row_counts = {
        "departments": len(departments),
        "daily_census": len(census),
        "encounters": len(encounters),
        "appointments": len(appointments),
        "claims": len(claims),
        "bi_requests": len(bi_requests),
    }
    print("Generated PHI-safe synthetic data:")
    for table, rows in row_counts.items():
        print(f"- {table}: {rows:,} rows")


if __name__ == "__main__":
    main()
