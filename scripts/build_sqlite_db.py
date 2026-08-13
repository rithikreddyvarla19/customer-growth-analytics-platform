"""Create local SQLite analytics database from processed CSV tables."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

TABLES = [
    "customers",
    "subscriptions",
    "campaigns",
    "orders",
    "web_events",
    "support_tickets",
    "churn_signals",
    "customer_360",
]


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    processed_dir = project_root / "data" / "processed"
    db_path = processed_dir / "customer_growth_analytics.db"
    schema_path = project_root / "sql" / "schema.sql"

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        with open(schema_path, "r", encoding="utf-8") as schema_file:
            conn.executescript(schema_file.read())

        for table in TABLES:
            table_path = processed_dir / f"{table}.csv"
            df = pd.read_csv(table_path)
            df.to_sql(table, conn, if_exists="append", index=False)

        conn.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
            CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date);
            CREATE INDEX IF NOT EXISTS idx_subscriptions_customer ON subscriptions(customer_id);
            CREATE INDEX IF NOT EXISTS idx_web_events_customer ON web_events(customer_id);
            CREATE INDEX IF NOT EXISTS idx_support_customer ON support_tickets(customer_id);
            CREATE INDEX IF NOT EXISTS idx_churn_customer ON churn_signals(customer_id);
            """
        )
    finally:
        conn.commit()
        conn.close()

    print(f"SQLite database created at {db_path}")


if __name__ == "__main__":
    main()
