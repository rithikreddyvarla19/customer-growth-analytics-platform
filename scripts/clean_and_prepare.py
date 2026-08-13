"""Clean and validate raw data into analysis-ready processed tables."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATE_COLUMNS = {
    "customers": ["signup_date"],
    "subscriptions": ["start_date", "end_date"],
    "campaigns": ["start_date", "end_date"],
    "orders": ["order_date"],
    "web_events": ["event_ts"],
    "support_tickets": ["created_at", "resolved_at"],
    "churn_signals": ["signal_date"],
}

ID_COLUMNS = {
    "customers": "customer_id",
    "subscriptions": "subscription_id",
    "campaigns": "campaign_id",
    "orders": "order_id",
    "web_events": "event_id",
    "support_tickets": "ticket_id",
}


def validate_input_contract(tables: dict[str, pd.DataFrame]) -> None:
    missing_tables = sorted(set(DATE_COLUMNS) - set(tables))
    if missing_tables:
        raise ValueError(f"missing required tables: {', '.join(missing_tables)}")
    errors: list[str] = []
    for table_name, date_columns in DATE_COLUMNS.items():
        required = set(date_columns)
        if table_name in ID_COLUMNS:
            required.add(ID_COLUMNS[table_name])
        if table_name != "customers":
            required.add("customer_id")
        missing = sorted(required - set(tables[table_name].columns))
        if missing:
            errors.append(f"{table_name}: {', '.join(missing)}")
    if errors:
        raise ValueError("missing required columns: " + "; ".join(errors))


def load_raw_tables(raw_dir: Path) -> dict[str, pd.DataFrame]:
    tables = {}
    for name in DATE_COLUMNS:
        path = raw_dir / f"{name}.csv"
        tables[name] = pd.read_csv(path)
    return tables


def parse_dates(tables: dict[str, pd.DataFrame]) -> None:
    validate_input_contract(tables)
    for table_name, cols in DATE_COLUMNS.items():
        for col in cols:
            tables[table_name][col] = pd.to_datetime(
                tables[table_name][col], errors="coerce"
            )


def deduplicate_tables(tables: dict[str, pd.DataFrame]) -> dict[str, int]:
    duplicate_stats: dict[str, int] = {}
    for name, id_col in ID_COLUMNS.items():
        before = len(tables[name])
        tables[name] = tables[name].drop_duplicates(subset=[id_col], keep="first")
        duplicate_stats[name] = before - len(tables[name])
    return duplicate_stats


def standardize_missing_values(tables: dict[str, pd.DataFrame]) -> None:
    tables["customers"]["acquisition_channel"] = tables["customers"][
        "acquisition_channel"
    ].fillna("Unknown")
    tables["subscriptions"]["plan_type"] = tables["subscriptions"]["plan_type"].fillna(
        "Basic"
    )
    tables["campaigns"]["spend"] = tables["campaigns"]["spend"].fillna(
        tables["campaigns"]["spend"].median()
    )

    orders = tables["orders"]
    orders["net_revenue"] = orders["net_revenue"].fillna(
        orders["order_amount"] - orders["discount_amount"]
    )
    orders["campaign_id"] = orders["campaign_id"].fillna(-1).astype(int)

    web = tables["web_events"]
    web["traffic_source"] = web["traffic_source"].fillna("Unknown")
    web["campaign_id"] = web["campaign_id"].fillna(-1).astype(int)

    support = tables["support_tickets"]
    support["satisfaction_score"] = support["satisfaction_score"].fillna(
        support["satisfaction_score"].median()
    )


def enforce_types(tables: dict[str, pd.DataFrame]) -> None:
    for table_name, id_col in ID_COLUMNS.items():
        tables[table_name][id_col] = tables[table_name][id_col].astype(int)

    for table_name in [
        "subscriptions",
        "orders",
        "web_events",
        "support_tickets",
        "churn_signals",
    ]:
        tables[table_name]["customer_id"] = tables[table_name]["customer_id"].astype(
            int
        )

    tables["orders"]["net_revenue"] = tables["orders"]["net_revenue"].round(2)
    tables["orders"]["order_amount"] = tables["orders"]["order_amount"].round(2)
    tables["orders"]["discount_amount"] = tables["orders"]["discount_amount"].round(2)
    tables["churn_signals"]["risk_score"] = tables["churn_signals"]["risk_score"].round(
        4
    )


def validate_foreign_keys(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    customer_ids = set(tables["customers"]["customer_id"].tolist())
    validation_rows = []

    for table_name in [
        "subscriptions",
        "orders",
        "web_events",
        "support_tickets",
        "churn_signals",
    ]:
        missing_count = int(
            (~tables[table_name]["customer_id"].isin(customer_ids)).sum()
        )
        validation_rows.append(
            {
                "check_name": f"fk_{table_name}_customer_id",
                "status": "PASS" if missing_count == 0 else "FAIL",
                "details": f"missing_customer_ids={missing_count}",
            }
        )

    for name, table in tables.items():
        validation_rows.append(
            {
                "check_name": f"nonzero_rows_{name}",
                "status": "PASS" if len(table) > 0 else "FAIL",
                "details": f"row_count={len(table)}",
            }
        )

    return pd.DataFrame(validation_rows)


def build_customer_360(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    customers = tables["customers"].copy()
    orders = tables["orders"]
    subscriptions = tables["subscriptions"]
    support = tables["support_tickets"]
    churn = tables["churn_signals"]

    order_summary = (
        orders.groupby("customer_id")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("net_revenue", "sum"),
            avg_order_value=("net_revenue", "mean"),
            last_order_date=("order_date", "max"),
        )
        .reset_index()
    )

    sub_summary = (
        subscriptions.sort_values("start_date")
        .drop_duplicates(subset=["customer_id"], keep="last")[
            ["customer_id", "status", "plan_type", "monthly_fee", "auto_renew"]
        ]
        .rename(columns={"status": "subscription_status", "plan_type": "current_plan"})
    )

    support_summary = (
        support.groupby("customer_id")
        .agg(
            support_tickets=("ticket_id", "count"),
            avg_ticket_satisfaction=("satisfaction_score", "mean"),
            avg_resolution_hours=("resolution_hours", "mean"),
        )
        .reset_index()
    )

    customer_360 = (
        customers.merge(order_summary, on="customer_id", how="left")
        .merge(sub_summary, on="customer_id", how="left")
        .merge(support_summary, on="customer_id", how="left")
        .merge(
            churn[["customer_id", "risk_score", "churn_flag"]],
            on="customer_id",
            how="left",
        )
    )

    fill_defaults = {
        "total_orders": 0,
        "total_revenue": 0,
        "avg_order_value": 0,
        "support_tickets": 0,
        "avg_ticket_satisfaction": customer_360["avg_ticket_satisfaction"].median(),
        "avg_resolution_hours": customer_360["avg_resolution_hours"].median(),
        "subscription_status": "No Subscription",
        "current_plan": "None",
        "monthly_fee": 0,
        "auto_renew": "No",
        "risk_score": 0,
        "churn_flag": 0,
    }
    customer_360 = customer_360.fillna(fill_defaults)
    customer_360["avg_order_value"] = customer_360["avg_order_value"].round(2)
    customer_360["total_revenue"] = customer_360["total_revenue"].round(2)
    customer_360["avg_ticket_satisfaction"] = customer_360[
        "avg_ticket_satisfaction"
    ].round(2)
    customer_360["avg_resolution_hours"] = customer_360["avg_resolution_hours"].round(2)

    return customer_360


def write_processed_tables(
    tables: dict[str, pd.DataFrame], customer_360: pd.DataFrame, processed_dir: Path
) -> None:
    processed_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(processed_dir / f"{name}.csv", index=False)
    customer_360.to_csv(processed_dir / "customer_360.csv", index=False)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"

    tables = load_raw_tables(raw_dir)
    parse_dates(tables)
    duplicates_removed = deduplicate_tables(tables)
    standardize_missing_values(tables)
    enforce_types(tables)

    validation_report = validate_foreign_keys(tables)
    quality_rows = [
        {
            "check_name": f"duplicates_removed_{table_name}",
            "status": "PASS",
            "details": f"rows_removed={removed}",
        }
        for table_name, removed in duplicates_removed.items()
    ]
    quality_report = pd.concat(
        [pd.DataFrame(quality_rows), validation_report], ignore_index=True
    )

    customer_360 = build_customer_360(tables)

    write_processed_tables(tables, customer_360, processed_dir)
    quality_report.to_csv(processed_dir / "data_quality_report.csv", index=False)

    print("Processed data created in data/processed")


if __name__ == "__main__":
    main()
