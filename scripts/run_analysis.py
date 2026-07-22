#!/usr/bin/env python3
"""Build SQLite views, QA outputs, and rendered evidence for the BI lab."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
IMAGE_DIR = ROOT / "docs" / "images"
DB_PATH = OUTPUT_DIR / "hospital_operations_bi_lab.sqlite"


def load_csvs(conn: sqlite3.Connection) -> dict[str, int]:
    row_counts = {}
    for path in sorted(DATA_DIR.glob("*.csv")):
        table = path.stem
        df = pd.read_csv(path)
        df.to_sql(table, conn, if_exists="replace", index=False)
        row_counts[table] = len(df)
    return row_counts


def execute_metric_layer(conn: sqlite3.Connection) -> None:
    sql_text = (ROOT / "analysis" / "sql_checks.sql").read_text()
    statements = [stmt.strip() for stmt in sql_text.split(";") if stmt.strip()]
    for statement in statements:
        if statement.upper().startswith("SELECT "):
            continue
        conn.execute(statement)
    conn.commit()


def run_quality_checks(conn: sqlite3.Connection) -> pd.DataFrame:
    sql_text = (ROOT / "analysis" / "sql_checks.sql").read_text()
    check_block = sql_text.split("-- Data quality checks.", 1)[1]
    check_sql = check_block[check_block.upper().index("SELECT ") :].strip()
    return pd.read_sql_query(check_sql, conn)


def save_query(conn: sqlite3.Connection, query: str, filename: str) -> pd.DataFrame:
    df = pd.read_sql_query(query, conn)
    df.to_csv(OUTPUT_DIR / filename, index=False)
    return df


def style_axes(ax, title: str, subtitle: str) -> None:
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9, color="#555555")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#dddddd", linewidth=0.7, alpha=0.7)


def make_images(conn: sqlite3.Connection, metrics: dict[str, float]) -> list[str]:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    saved = []

    ops = pd.read_sql_query(
        """
        SELECT o.month, o.department_id, o.avg_los_days, b.occupancy_rate_pct
        FROM v_department_monthly_operations o
        LEFT JOIN v_bed_occupancy b
          ON b.month = o.month AND b.department_id = o.department_id
        WHERE o.department_id IN ('ED', 'MED', 'ICU', 'CARD')
        ORDER BY o.month, o.department_id
        """,
        conn,
    )
    fig, ax1 = plt.subplots(figsize=(10.5, 5.6))
    for dept, group in ops.groupby("department_id"):
        ax1.plot(group["month"], group["avg_los_days"], marker="o", linewidth=2, label=f"{dept} LOS")
    ax1.set_ylabel("Average length of stay, days")
    ax1.tick_params(axis="x", rotation=45)
    ax2 = ax1.twinx()
    occ = ops.groupby("month", as_index=False)["occupancy_rate_pct"].mean()
    ax2.bar(occ["month"], occ["occupancy_rate_pct"], color="#98c1d9", alpha=0.26, label="Avg occupancy")
    ax2.set_ylabel("Average occupancy %")
    style_axes(ax1, "Throughput pressure: LOS and occupancy trend", "Pairs care-flow speed with constrained bed utilization across inpatient departments.")
    lines, labels = ax1.get_legend_handles_labels()
    bars, bar_labels = ax2.get_legend_handles_labels()
    ax1.legend(lines + bars, labels + bar_labels, loc="upper left", ncols=2, fontsize=8)
    fig.tight_layout()
    path = IMAGE_DIR / "throughput_los_occupancy.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    saved.append(str(path.relative_to(ROOT)))

    rev = pd.read_sql_query(
        """
        SELECT payer_type,
               SUM(billed_amount_usd) AS billed,
               SUM(paid_amount_usd) AS paid,
               AVG(denial_rate_pct) AS denial_rate_pct,
               AVG(avg_days_to_payment) AS avg_days_to_payment
        FROM v_revenue_cycle
        GROUP BY payer_type
        ORDER BY denial_rate_pct DESC
        """,
        conn,
    )
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.bar(rev["payer_type"], rev["denial_rate_pct"], color=["#d1495b", "#edae49", "#00798c", "#30638e", "#57a773"])
    ax.set_ylabel("Average denial rate %")
    style_axes(ax, "Revenue-cycle exception pressure by payer", "Highlights payer segments where billing review and training can reduce avoidable denials.")
    for idx, row in rev.iterrows():
        ax.text(idx, row["denial_rate_pct"] + 0.45, f"${row['billed']/1000:.0f}k billed", ha="center", fontsize=8)
    fig.tight_layout()
    path = IMAGE_DIR / "revenue_cycle_denial_pressure.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    saved.append(str(path.relative_to(ROOT)))

    access = pd.read_sql_query(
        """
        SELECT referral_origin,
               SUM(scheduled_visits) AS visits,
               AVG(no_show_rate_pct) AS no_show_rate_pct,
               AVG(intake_conversion_pct) AS intake_conversion_pct,
               AVG(avg_lead_time_days) AS avg_lead_time_days
        FROM v_access_flow
        GROUP BY referral_origin
        ORDER BY no_show_rate_pct DESC
        """,
        conn,
    )
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.scatter(access["avg_lead_time_days"], access["no_show_rate_pct"], s=access["visits"] / 3, color="#3d5a80", alpha=0.72)
    for _, row in access.iterrows():
        ax.annotate(row["referral_origin"], (row["avg_lead_time_days"], row["no_show_rate_pct"]), xytext=(5, 4), textcoords="offset points", fontsize=8)
    ax.set_xlabel("Average lead time, days")
    ax.set_ylabel("No-show rate %")
    style_axes(ax, "Access flow risk by referral origin", "Longer lead times and travel complexity concentrate avoidable capacity loss.")
    fig.tight_layout()
    path = IMAGE_DIR / "access_flow_referral_risk.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    saved.append(str(path.relative_to(ROOT)))

    return saved


def write_executive_findings(metrics: dict[str, float], images: list[str]) -> None:
    body = f"""# Executive Findings

This analysis uses synthetic, PHI-safe hospital operations data to model the kind of SQL-backed reporting package a regional medical center analytics team could maintain for operational leaders.

## Findings

- Inpatient throughput needs department-level attention: average length of stay is {metrics['avg_los']:.2f} days, and the highest monthly occupancy signal reaches {metrics['max_occupancy']:.1f}%.
- Patient access risk is concentrated in referral-origin workflows: the synthetic no-show rate averages {metrics['no_show_rate']:.1f}%, with non-Guam referrals showing longer lead times and higher capacity loss.
- Revenue-cycle quality has measurable exception pressure: the blended denial rate is {metrics['denial_rate']:.1f}% across ${metrics['billed_total']:,.0f} in synthetic billed charges.
- BI enablement is part of the operating problem, not a side activity: request turnaround averages {metrics['avg_turnaround']:.1f} days, and self-serve adoption averages {metrics['self_serve']:.1f}%.

## Recommendations

- Publish one governed SQL metric layer for throughput, access, revenue-cycle, quality, and BI enablement so department leaders see the same definitions.
- Prioritize denial-review training for payer/department combinations above the blended denial baseline, then monitor first-bill lag and payment timing monthly.
- Create a referral-origin access huddle for longer lead-time segments, pairing scheduling reminders with capacity release rules for high no-show risk.
- Use the BI request log as an adoption backlog: convert repeat ad hoc asks into maintained views and measure turnaround reduction after training.

## Evidence Inventory

- `{images[0]}`: LOS and occupancy evidence for throughput prioritization.
- `{images[1]}`: payer denial pressure evidence for revenue-cycle improvement.
- `{images[2]}`: referral-origin no-show evidence for access workflow action.

## Non-Claims

The data is fully synthetic and does not represent Guam Regional Medical City operations, patient outcomes, reimbursement, staffing, or PHI.
"""
    (ROOT / "analysis" / "executive_findings.md").write_text(body)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    try:
        row_counts = load_csvs(conn)
        execute_metric_layer(conn)
        quality = run_quality_checks(conn)
        quality.to_csv(OUTPUT_DIR / "data_quality_checks.csv", index=False)

        monthly_ops = save_query(conn, "SELECT * FROM v_department_monthly_operations ORDER BY month, department_id", "department_monthly_operations.csv")
        occupancy = save_query(conn, "SELECT * FROM v_bed_occupancy ORDER BY month, department_id", "bed_occupancy_monthly.csv")
        revenue = save_query(conn, "SELECT * FROM v_revenue_cycle ORDER BY month, payer_type, department_id", "revenue_cycle_monthly.csv")
        access = save_query(conn, "SELECT * FROM v_access_flow ORDER BY month, department_id, referral_origin", "access_flow_monthly.csv")
        bi = save_query(conn, "SELECT * FROM v_bi_enablement ORDER BY month, stakeholder_team, request_type", "bi_enablement_monthly.csv")

        metrics = {
            "avg_los": float(monthly_ops["avg_los_days"].mean()),
            "max_occupancy": float(occupancy["occupancy_rate_pct"].max()),
            "no_show_rate": float(access["no_show_rate_pct"].mean()),
            "denial_rate": float(revenue["denial_rate_pct"].mean()),
            "billed_total": float(revenue["billed_amount_usd"].sum()),
            "avg_turnaround": float(bi["avg_turnaround_days"].mean()),
            "self_serve": float(bi["avg_self_serve_adoption_pct"].mean()),
            "total_rows": int(sum(row_counts.values())),
            "quality_issues": int(quality["issue_count"].sum()),
        }
        images = make_images(conn, metrics)
        write_executive_findings(metrics, images)
        (OUTPUT_DIR / "metrics_summary.json").write_text(json.dumps({"row_counts": row_counts, "metrics": metrics, "images": images}, indent=2) + "\n")

        print("Analysis complete:")
        print(f"- SQLite database: {DB_PATH.relative_to(ROOT)}")
        print(f"- Output CSV files: {len(list(OUTPUT_DIR.glob('*.csv')))}")
        print(f"- Evidence images: {', '.join(images)}")
        print(f"- Data quality issue count: {metrics['quality_issues']}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
