"""Run Python-based analytics and visualizations for stakeholder-ready insights."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid")


def ensure_dirs(project_root: Path) -> tuple[Path, Path]:
    outputs_dir = project_root / "outputs"
    figures_dir = outputs_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    return outputs_dir, figures_dir


def export_cohort_analysis(
    conn: sqlite3.Connection, outputs_dir: Path, figures_dir: Path
) -> pd.DataFrame:
    cohort_query = """
    WITH first_signup AS (
        SELECT customer_id, strftime('%Y-%m-01', signup_date) AS cohort_month
        FROM customers
    ),
    activity AS (
        SELECT customer_id, strftime('%Y-%m-01', order_date) AS activity_month
        FROM orders
        GROUP BY customer_id, strftime('%Y-%m-01', order_date)
    ),
    joined AS (
        SELECT
            f.cohort_month,
            a.activity_month,
            ((CAST(strftime('%Y', a.activity_month) AS INTEGER) - CAST(strftime('%Y', f.cohort_month) AS INTEGER)) * 12)
            + (CAST(strftime('%m', a.activity_month) AS INTEGER) - CAST(strftime('%m', f.cohort_month) AS INTEGER)) AS month_number,
            COUNT(DISTINCT a.customer_id) AS active_customers
        FROM first_signup f
        JOIN activity a ON f.customer_id = a.customer_id
        WHERE a.activity_month >= f.cohort_month
        GROUP BY 1, 2, 3
    ),
    size_table AS (
        SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
        FROM first_signup
        GROUP BY 1
    )
    SELECT
        j.cohort_month,
        j.activity_month,
        j.month_number,
        s.cohort_size,
        j.active_customers,
        ROUND(1.0 * j.active_customers / s.cohort_size, 4) AS retention_rate
    FROM joined j
    JOIN size_table s ON j.cohort_month = s.cohort_month
    WHERE j.month_number BETWEEN 0 AND 12
    ORDER BY j.cohort_month, j.month_number;
    """

    cohort_df = pd.read_sql_query(cohort_query, conn)
    cohort_df.to_csv(outputs_dir / "cohort_analysis_output.csv", index=False)

    cohort_pivot = cohort_df.pivot_table(
        index="cohort_month",
        columns="month_number",
        values="retention_rate",
        aggfunc="mean",
    )
    plt.figure(figsize=(12, 5))
    sns.heatmap(cohort_pivot, cmap="Blues", linewidths=0.2)
    plt.title("Customer Cohort Retention Heatmap")
    plt.tight_layout()
    plt.savefig(figures_dir / "cohort_retention_heatmap.png", dpi=150)
    plt.close()

    return cohort_df


def export_churn_analysis(
    conn: sqlite3.Connection, outputs_dir: Path, figures_dir: Path
) -> pd.DataFrame:
    churn_df = pd.read_sql_query(
        """
        SELECT
            c.customer_id,
            c.acquisition_channel,
            c.country,
            c.device_preference,
            cs.days_since_last_activity,
            cs.payment_failures,
            cs.support_contacts_30d,
            cs.last_nps_score,
            cs.risk_score,
            cs.churn_flag,
            COALESCE(o.total_revenue, 0) AS total_revenue,
            COALESCE(o.total_orders, 0) AS total_orders
        FROM churn_signals cs
        JOIN customers c ON cs.customer_id = c.customer_id
        LEFT JOIN (
            SELECT customer_id, SUM(net_revenue) AS total_revenue, COUNT(order_id) AS total_orders
            FROM orders
            GROUP BY customer_id
        ) o ON cs.customer_id = o.customer_id
        """,
        conn,
    )

    churn_df["risk_band"] = pd.cut(
        churn_df["risk_score"],
        bins=[-0.01, 0.35, 0.58, 1.0],
        labels=["Low", "Medium", "High"],
    )
    churn_df.to_csv(outputs_dir / "churn_analysis_output.csv", index=False)

    plt.figure(figsize=(8, 5))
    band_summary = (
        churn_df.groupby("risk_band", observed=False)["customer_id"]
        .count()
        .reset_index(name="customers")
    )
    sns.barplot(
        data=band_summary,
        x="risk_band",
        y="customers",
        hue="risk_band",
        palette="flare",
        legend=False,
    )
    plt.title("Customer Risk Band Distribution")
    plt.tight_layout()
    plt.savefig(figures_dir / "churn_risk_distribution.png", dpi=150)
    plt.close()

    return churn_df


def export_campaign_analysis(
    conn: sqlite3.Connection, outputs_dir: Path, figures_dir: Path
) -> pd.DataFrame:
    campaign_df = pd.read_sql_query(
        """
        SELECT
            c.campaign_id,
            c.campaign_name,
            c.channel,
            c.spend,
            c.clicks,
            c.conversions,
            c.attributed_revenue,
            COALESCE(o.orders, 0) AS tracked_orders,
            COALESCE(o.order_revenue, 0) AS tracked_order_revenue
        FROM campaigns c
        LEFT JOIN (
            SELECT campaign_id, COUNT(order_id) AS orders, SUM(net_revenue) AS order_revenue
            FROM orders
            WHERE campaign_id != -1
            GROUP BY campaign_id
        ) o ON c.campaign_id = o.campaign_id
        """,
        conn,
    )

    campaign_df["roi_proxy"] = np.where(
        campaign_df["spend"] > 0,
        (campaign_df["attributed_revenue"] - campaign_df["spend"])
        / campaign_df["spend"],
        0,
    )
    campaign_df["conversion_rate"] = np.where(
        campaign_df["clicks"] > 0, campaign_df["conversions"] / campaign_df["clicks"], 0
    )
    campaign_df["cac_proxy"] = np.where(
        campaign_df["conversions"] > 0,
        campaign_df["spend"] / campaign_df["conversions"],
        np.nan,
    )
    campaign_df.to_csv(outputs_dir / "campaign_performance_output.csv", index=False)

    median_spend = campaign_df["spend"].median()
    high_spend = campaign_df.loc[
        campaign_df["spend"] >= median_spend, "conversion_rate"
    ]
    low_spend = campaign_df.loc[campaign_df["spend"] < median_spend, "conversion_rate"]
    t_stat, p_value = stats.ttest_ind(
        high_spend, low_spend, equal_var=False, nan_policy="omit"
    )

    test_result = pd.DataFrame(
        [
            {
                "test": "high_vs_low_spend_conversion_rate",
                "high_group_mean": round(high_spend.mean(), 4),
                "low_group_mean": round(low_spend.mean(), 4),
                "t_statistic": round(float(t_stat), 4),
                "p_value": round(float(p_value), 6),
            }
        ]
    )
    test_result.to_csv(outputs_dir / "campaign_uplift_test_output.csv", index=False)

    plt.figure(figsize=(10, 5))
    plot_df = campaign_df.sort_values("roi_proxy", ascending=False).head(12)
    sns.barplot(
        data=plot_df, y="campaign_name", x="roi_proxy", hue="channel", dodge=False
    )
    plt.title("Top Campaigns by ROI Proxy")
    plt.xlabel("ROI Proxy")
    plt.ylabel("Campaign")
    plt.legend(loc="lower right", fontsize=8)
    plt.tight_layout()
    plt.savefig(figures_dir / "campaign_roi_top12.png", dpi=150)
    plt.close()

    return campaign_df


def export_segmentation(outputs_dir: Path, churn_df: pd.DataFrame) -> pd.DataFrame:
    segmentation = churn_df.copy()
    segmentation["value_tier"] = pd.qcut(
        segmentation["total_revenue"], q=4, labels=["Low", "Mid", "Upper-Mid", "High"]
    )
    segmentation["segment"] = np.select(
        [
            (segmentation["value_tier"] == "High")
            & (segmentation["risk_score"] < 0.58),
            (segmentation["value_tier"].isin(["High", "Upper-Mid"]))
            & (segmentation["risk_score"] >= 0.58),
            (segmentation["value_tier"].isin(["Mid", "Upper-Mid"]))
            & (segmentation["risk_score"] < 0.58),
        ],
        ["High Value Loyal", "At Risk High Value", "Growth Potential"],
        default="Low Value / High Risk",
    )

    segment_output = (
        segmentation.groupby(
            ["segment", "acquisition_channel", "device_preference"], observed=False
        )
        .agg(
            customers=("customer_id", "count"),
            avg_revenue=("total_revenue", "mean"),
            avg_orders=("total_orders", "mean"),
            churn_rate=("churn_flag", "mean"),
        )
        .reset_index()
        .sort_values("customers", ascending=False)
    )
    segment_output["avg_revenue"] = segment_output["avg_revenue"].round(2)
    segment_output["avg_orders"] = segment_output["avg_orders"].round(2)
    segment_output["churn_rate"] = segment_output["churn_rate"].round(4)
    segment_output.to_csv(outputs_dir / "segmentation_output.csv", index=False)

    return segment_output


def export_trends(
    conn: sqlite3.Connection, outputs_dir: Path, figures_dir: Path
) -> pd.DataFrame:
    trend_df = pd.read_sql_query(
        """
        SELECT
            strftime('%Y-%m-01', o.order_date) AS month,
            SUM(o.net_revenue) AS revenue,
            COUNT(DISTINCT o.customer_id) AS purchasing_customers,
            COUNT(o.order_id) AS orders,
            AVG(o.net_revenue) AS average_order_value
        FROM orders o
        GROUP BY 1
        ORDER BY 1
        """,
        conn,
    )
    trend_df.to_csv(outputs_dir / "trend_analysis_output.csv", index=False)

    plt.figure(figsize=(10, 5))
    sns.lineplot(data=trend_df, x="month", y="revenue", marker="o")
    plt.xticks(rotation=45, ha="right")
    plt.title("Monthly Revenue Trend")
    plt.tight_layout()
    plt.savefig(figures_dir / "monthly_revenue_trend.png", dpi=150)
    plt.close()

    return trend_df


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    db_path = project_root / "data" / "processed" / "customer_growth_analytics.db"

    outputs_dir, figures_dir = ensure_dirs(project_root)

    conn = sqlite3.connect(db_path)
    try:
        cohort_df = export_cohort_analysis(conn, outputs_dir, figures_dir)
        churn_df = export_churn_analysis(conn, outputs_dir, figures_dir)
        campaign_df = export_campaign_analysis(conn, outputs_dir, figures_dir)
        segmentation_df = export_segmentation(outputs_dir, churn_df)
        trend_df = export_trends(conn, outputs_dir, figures_dir)

        summary = pd.DataFrame(
            [
                {
                    "metric": "latest_month_revenue",
                    "value": round(float(trend_df.iloc[-1]["revenue"]), 2),
                },
                {
                    "metric": "mean_retention_month_3",
                    "value": round(
                        float(
                            cohort_df.loc[
                                cohort_df["month_number"] == 3, "retention_rate"
                            ].mean()
                        ),
                        4,
                    ),
                },
                {
                    "metric": "high_risk_customers",
                    "value": int((churn_df["risk_score"] >= 0.58).sum()),
                },
                {
                    "metric": "median_campaign_roi_proxy",
                    "value": round(float(campaign_df["roi_proxy"].median()), 4),
                },
                {
                    "metric": "largest_segment_customers",
                    "value": int(segmentation_df["customers"].max()),
                },
            ]
        )
        summary.to_csv(outputs_dir / "python_analysis_summary.csv", index=False)
    finally:
        conn.close()

    print("Python analytics outputs written to outputs/")


if __name__ == "__main__":
    main()
