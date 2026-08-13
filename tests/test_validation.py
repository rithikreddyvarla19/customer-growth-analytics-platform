from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from scripts.clean_and_prepare import validate_input_contract

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_expected_artifacts_exist() -> None:
    expected_paths = [
        PROJECT_ROOT / "data" / "processed" / "customers.csv",
        PROJECT_ROOT / "data" / "processed" / "subscriptions.csv",
        PROJECT_ROOT / "data" / "processed" / "orders.csv",
        PROJECT_ROOT / "data" / "processed" / "customer_360.csv",
        PROJECT_ROOT / "outputs" / "kpi_summary.csv",
        PROJECT_ROOT / "outputs" / "cohort_analysis_output.csv",
        PROJECT_ROOT / "outputs" / "churn_analysis_output.csv",
        PROJECT_ROOT / "outputs" / "campaign_performance_output.csv",
        PROJECT_ROOT / "outputs" / "segmentation_output.csv",
        PROJECT_ROOT
        / "outputs"
        / "dashboard_ready"
        / "dashboard_executive_overview.csv",
    ]

    for path in expected_paths:
        assert path.exists(), f"Missing expected artifact: {path}"


def test_key_columns_exist() -> None:
    customers = pd.read_csv(PROJECT_ROOT / "data" / "processed" / "customers.csv")
    orders = pd.read_csv(PROJECT_ROOT / "data" / "processed" / "orders.csv")
    kpi = pd.read_csv(PROJECT_ROOT / "outputs" / "kpi_summary.csv")

    assert {"customer_id", "signup_date", "acquisition_channel"}.issubset(
        customers.columns
    )
    assert {"order_id", "customer_id", "order_date", "net_revenue"}.issubset(
        orders.columns
    )
    assert {"kpi_name", "kpi_value"}.issubset(kpi.columns)


def test_nonzero_row_counts() -> None:
    for table in [
        "customers",
        "subscriptions",
        "orders",
        "web_events",
        "support_tickets",
        "churn_signals",
        "customer_360",
    ]:
        df = pd.read_csv(PROJECT_ROOT / "data" / "processed" / f"{table}.csv")
        assert len(df) > 0, f"Table has zero rows: {table}"


def test_core_kpis_generated() -> None:
    kpi = pd.read_csv(PROJECT_ROOT / "outputs" / "kpi_summary.csv")
    required = {
        "total_customers",
        "active_subscribers",
        "subscription_churn_rate",
        "monthly_recurring_revenue_proxy",
        "average_order_value",
        "repeat_purchase_rate",
        "campaign_roi_proxy",
    }
    present = set(kpi["kpi_name"].tolist())
    assert required.issubset(present)

    total_customers = float(
        kpi.loc[kpi["kpi_name"] == "total_customers", "kpi_value"].iloc[0]
    )
    aov = float(kpi.loc[kpi["kpi_name"] == "average_order_value", "kpi_value"].iloc[0])
    assert total_customers > 0
    assert aov > 0


def test_input_contract_rejects_missing_tables() -> None:
    with pytest.raises(ValueError, match="missing required tables"):
        validate_input_contract({"customers": pd.DataFrame()})
