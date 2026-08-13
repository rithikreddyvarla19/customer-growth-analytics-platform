"""Run SQL analysis files and export dashboard-ready CSV outputs."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

QUERY_FILES = {
    "monthly_kpis": "01_monthly_kpis.sql",
    "retention_cohort": "02_retention_cohort.sql",
    "customer_segmentation": "03_customer_segmentation.sql",
    "campaign_performance": "04_campaign_performance.sql",
    "funnel_dropoff": "05_funnel_dropoff.sql",
    "revenue_geo_device_channel": "06_revenue_geo_device_channel.sql",
    "support_burden": "07_support_burden.sql",
}


def scalar_query(conn: sqlite3.Connection, query: str) -> float:
    return float(pd.read_sql_query(query, conn).iloc[0, 0])


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    db_path = project_root / "data" / "processed" / "customer_growth_analytics.db"
    sql_dir = project_root / "sql"
    outputs_dir = project_root / "outputs"
    sql_out_dir = outputs_dir / "sql"
    sql_out_dir.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    try:
        for output_name, sql_file in QUERY_FILES.items():
            with open(sql_dir / sql_file, "r", encoding="utf-8") as query_file:
                query = query_file.read()
            result_df = pd.read_sql_query(query, conn)
            result_df.to_csv(sql_out_dir / f"{output_name}.csv", index=False)

        kpi_summary = pd.DataFrame(
            [
                {
                    "kpi_name": "total_customers",
                    "kpi_value": int(
                        scalar_query(conn, "SELECT COUNT(*) FROM customers")
                    ),
                },
                {
                    "kpi_name": "active_subscribers",
                    "kpi_value": int(
                        scalar_query(
                            conn,
                            "SELECT COUNT(*) FROM subscriptions WHERE status = 'Active'",
                        )
                    ),
                },
                {
                    "kpi_name": "subscription_churn_rate",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT AVG(CASE WHEN status='Cancelled' THEN 1.0 ELSE 0 END) FROM subscriptions",
                        ),
                        4,
                    ),
                },
                {
                    "kpi_name": "monthly_recurring_revenue_proxy",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT SUM(monthly_fee) FROM subscriptions WHERE status='Active'",
                        ),
                        2,
                    ),
                },
                {
                    "kpi_name": "average_order_value",
                    "kpi_value": round(
                        scalar_query(conn, "SELECT AVG(net_revenue) FROM orders"), 2
                    ),
                },
                {
                    "kpi_name": "repeat_purchase_rate",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT AVG(CASE WHEN order_count > 1 THEN 1.0 ELSE 0 END) FROM (SELECT customer_id, COUNT(*) AS order_count FROM orders GROUP BY customer_id)",
                        ),
                        4,
                    ),
                },
                {
                    "kpi_name": "campaign_roi_proxy",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT (SUM(attributed_revenue)-SUM(spend))/SUM(spend) FROM campaigns",
                        ),
                        4,
                    ),
                },
                {
                    "kpi_name": "conversion_event_rate",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT AVG(is_conversion_event * 1.0) FROM web_events",
                        ),
                        4,
                    ),
                },
                {
                    "kpi_name": "support_ticket_burden_per_customer",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT COUNT(*) * 1.0 / COUNT(DISTINCT customer_id) FROM support_tickets",
                        ),
                        4,
                    ),
                },
                {
                    "kpi_name": "high_risk_customer_share",
                    "kpi_value": round(
                        scalar_query(
                            conn,
                            "SELECT AVG(CASE WHEN risk_score >= 0.58 THEN 1.0 ELSE 0 END) FROM churn_signals",
                        ),
                        4,
                    ),
                },
            ]
        )
        kpi_summary.to_csv(outputs_dir / "kpi_summary.csv", index=False)
    finally:
        conn.close()

    print("SQL analysis outputs written to outputs/sql and outputs/kpi_summary.csv")


if __name__ == "__main__":
    main()
