"""Prepare dashboard-ready extracts for BI tools and Excel stakeholders."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    outputs_dir = project_root / "outputs"
    sql_dir = outputs_dir / "sql"
    dashboard_dir = outputs_dir / "dashboard_ready"
    dashboard_dir.mkdir(parents=True, exist_ok=True)

    monthly_kpis = pd.read_csv(sql_dir / "monthly_kpis.csv")
    retention = pd.read_csv(sql_dir / "retention_cohort.csv")
    campaign = pd.read_csv(sql_dir / "campaign_performance.csv")
    segmentation = pd.read_csv(sql_dir / "customer_segmentation.csv")
    funnel = pd.read_csv(sql_dir / "funnel_dropoff.csv")
    geo = pd.read_csv(sql_dir / "revenue_geo_device_channel.csv")
    support = pd.read_csv(sql_dir / "support_burden.csv")
    kpi_summary = pd.read_csv(outputs_dir / "kpi_summary.csv")

    monthly_kpis.to_csv(dashboard_dir / "dashboard_executive_overview.csv", index=False)
    retention.to_csv(dashboard_dir / "dashboard_retention_churn.csv", index=False)
    campaign.to_csv(dashboard_dir / "dashboard_marketing_conversion.csv", index=False)
    segmentation.to_csv(
        dashboard_dir / "dashboard_revenue_segmentation.csv", index=False
    )

    packaged = {
        "kpi_summary": kpi_summary,
        "monthly_kpis": monthly_kpis,
        "retention": retention,
        "campaign": campaign,
        "segmentation": segmentation,
        "funnel": funnel,
        "geo": geo,
        "support": support,
    }

    with pd.ExcelWriter(
        outputs_dir / "customer_growth_analytics_outputs.xlsx", engine="openpyxl"
    ) as writer:
        for sheet_name, data in packaged.items():
            data.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    print("Dashboard-ready CSV and Excel outputs generated in outputs/dashboard_ready")


if __name__ == "__main__":
    main()
