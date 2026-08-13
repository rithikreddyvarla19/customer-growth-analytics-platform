"""Generate realistic synthetic data for a subscription + ecommerce hybrid business."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
CUSTOMER_COUNT = 6000


def _weighted_choice(
    rng: np.random.Generator, values: list[str], probs: list[float], size: int
) -> np.ndarray:
    return rng.choice(values, size=size, p=probs)


def build_customers(rng: np.random.Generator) -> pd.DataFrame:
    customer_ids = np.arange(100000, 100000 + CUSTOMER_COUNT)
    signup_dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 730, size=CUSTOMER_COUNT), unit="D"
    )

    countries = _weighted_choice(
        rng, ["USA", "Canada", "UK"], [0.76, 0.16, 0.08], CUSTOMER_COUNT
    )
    states = _weighted_choice(
        rng,
        ["CA", "NY", "TX", "FL", "WA", "IL", "MA", "ON", "BC", "ENG"],
        [0.16, 0.12, 0.12, 0.10, 0.08, 0.08, 0.07, 0.10, 0.09, 0.08],
        CUSTOMER_COUNT,
    )
    cities = _weighted_choice(
        rng,
        [
            "San Francisco",
            "New York",
            "Austin",
            "Miami",
            "Seattle",
            "Chicago",
            "Boston",
            "Toronto",
            "Vancouver",
            "London",
        ],
        [0.10, 0.14, 0.09, 0.08, 0.08, 0.10, 0.07, 0.13, 0.11, 0.10],
        CUSTOMER_COUNT,
    )
    acquisition_channel = _weighted_choice(
        rng,
        ["Paid Search", "Organic", "Social", "Email", "Referral", "Affiliate"],
        [0.24, 0.26, 0.18, 0.12, 0.12, 0.08],
        CUSTOMER_COUNT,
    )
    device_preference = _weighted_choice(
        rng, ["Mobile", "Desktop", "Tablet"], [0.58, 0.36, 0.06], CUSTOMER_COUNT
    )
    age_group = _weighted_choice(
        rng,
        ["18-24", "25-34", "35-44", "45-54", "55+"],
        [0.18, 0.31, 0.24, 0.16, 0.11],
        CUSTOMER_COUNT,
    )

    customers = pd.DataFrame(
        {
            "customer_id": customer_ids,
            "signup_date": signup_dates,
            "country": countries,
            "state": states,
            "city": cities,
            "acquisition_channel": acquisition_channel,
            "device_preference": device_preference,
            "age_group": age_group,
        }
    )

    dupes = customers.sample(120, random_state=SEED)
    customers_dirty = pd.concat([customers, dupes], ignore_index=True)
    missing_idx = customers_dirty.sample(90, random_state=SEED + 1).index
    customers_dirty.loc[missing_idx, "acquisition_channel"] = np.nan
    return customers_dirty


def build_subscriptions(
    customers: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    eligible = customers.drop_duplicates(subset=["customer_id"])
    sub_customers = eligible.sample(frac=0.72, random_state=SEED)

    start_dates = sub_customers["signup_date"] + pd.to_timedelta(
        rng.integers(0, 45, size=len(sub_customers)), unit="D"
    )
    plan_type = _weighted_choice(
        rng, ["Basic", "Standard", "Premium"], [0.44, 0.38, 0.18], len(sub_customers)
    )
    monthly_fee = np.select(
        [plan_type == "Basic", plan_type == "Standard", plan_type == "Premium"],
        [19.0, 39.0, 79.0],
    )
    billing_cycle = _weighted_choice(
        rng, ["Monthly", "Annual"], [0.82, 0.18], len(sub_customers)
    )
    auto_renew = _weighted_choice(rng, ["Yes", "No"], [0.74, 0.26], len(sub_customers))
    cancelled = rng.random(len(sub_customers)) < 0.24

    cancellation_windows = pd.Series(
        pd.to_timedelta(rng.integers(40, 420, size=len(sub_customers)), unit="D"),
        index=sub_customers.index,
    )
    end_dates = pd.Series(pd.NaT, index=sub_customers.index, dtype="datetime64[ns]")
    end_dates.loc[cancelled] = (
        start_dates.loc[cancelled] + cancellation_windows.loc[cancelled]
    ).values

    status = np.where(cancelled, "Cancelled", "Active")
    cancel_reason = np.full(len(sub_customers), None, dtype=object)
    cancel_reason[cancelled] = _weighted_choice(
        rng,
        ["Price", "Low Usage", "Switch Competitor", "Service Issue"],
        [0.31, 0.27, 0.23, 0.19],
        int(cancelled.sum()),
    )

    subscriptions = pd.DataFrame(
        {
            "subscription_id": np.arange(200000, 200000 + len(sub_customers)),
            "customer_id": sub_customers["customer_id"].values,
            "plan_type": plan_type,
            "start_date": start_dates.values,
            "end_date": end_dates.values,
            "status": status,
            "monthly_fee": monthly_fee,
            "billing_cycle": billing_cycle,
            "auto_renew": auto_renew,
            "cancel_reason": cancel_reason,
        }
    )

    bad_rows = subscriptions.sample(80, random_state=SEED + 2).copy()
    subscriptions_dirty = pd.concat([subscriptions, bad_rows], ignore_index=True)
    subscriptions_dirty.loc[
        subscriptions_dirty.sample(65, random_state=SEED + 3).index, "plan_type"
    ] = np.nan
    return subscriptions_dirty


def build_campaigns(rng: np.random.Generator) -> pd.DataFrame:
    campaigns = []
    channels = ["Paid Search", "Social", "Display", "Email", "Affiliate"]
    for idx in range(1, 31):
        start = pd.Timestamp("2024-01-01") + pd.Timedelta(
            days=int(rng.integers(0, 680))
        )
        duration = int(rng.integers(15, 55))
        end = start + pd.Timedelta(days=duration)
        spend = float(rng.uniform(2000, 28000))
        impressions = int(rng.integers(50000, 450000))
        ctr = float(rng.uniform(0.01, 0.05))
        clicks = int(impressions * ctr)
        conv_rate = float(rng.uniform(0.02, 0.14))
        conversions = int(clicks * conv_rate)
        attributed_revenue = round(conversions * float(rng.uniform(70, 220)), 2)

        campaigns.append(
            {
                "campaign_id": 3000 + idx,
                "campaign_name": f"Campaign_{idx:02d}",
                "channel": channels[idx % len(channels)],
                "start_date": start,
                "end_date": end,
                "spend": round(spend, 2),
                "target_segment": _weighted_choice(
                    rng,
                    ["New Users", "Dormant", "High Value", "Price Sensitive"],
                    [0.34, 0.21, 0.23, 0.22],
                    1,
                )[0],
                "impressions": impressions,
                "clicks": clicks,
                "conversions": conversions,
                "attributed_revenue": attributed_revenue,
            }
        )

    campaign_df = pd.DataFrame(campaigns)
    campaign_df.loc[campaign_df.sample(2, random_state=SEED + 4).index, "spend"] = (
        np.nan
    )
    return campaign_df


def build_orders(
    customers: pd.DataFrame, campaigns: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    unique_customers = customers.drop_duplicates(subset=["customer_id"])
    order_counts = rng.poisson(lam=3.5, size=len(unique_customers))
    order_counts = np.clip(order_counts, 0, 12)

    rows = []
    campaign_ids = campaigns["campaign_id"].tolist() + [None] * 4
    categories = ["Supplements", "Accessories", "Digital", "Nutrition", "Fitness"]
    payment_methods = ["Card", "PayPal", "ApplePay", "GooglePay"]

    order_id = 400000
    for customer_id, channel, n_orders in zip(
        unique_customers["customer_id"].values,
        unique_customers["acquisition_channel"].values,
        order_counts,
    ):
        if n_orders == 0:
            continue
        order_days = rng.integers(0, 710, size=n_orders)
        for day in order_days:
            order_date = pd.Timestamp("2024-01-01") + pd.Timedelta(days=int(day))
            gross = float(rng.gamma(shape=3.5, scale=21.0)) + 8
            discount = round(gross * float(rng.uniform(0.0, 0.22)), 2)
            net = round(gross - discount, 2)
            rows.append(
                {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "order_date": order_date,
                    "order_amount": round(gross, 2),
                    "discount_amount": discount,
                    "net_revenue": net,
                    "product_category": categories[
                        int(rng.integers(0, len(categories)))
                    ],
                    "payment_method": payment_methods[
                        int(rng.integers(0, len(payment_methods)))
                    ],
                    "campaign_id": campaign_ids[
                        int(rng.integers(0, len(campaign_ids)))
                    ],
                    "channel": channel,
                    "device_type": _weighted_choice(
                        rng, ["Mobile", "Desktop", "Tablet"], [0.57, 0.37, 0.06], 1
                    )[0],
                }
            )
            order_id += 1

    orders = pd.DataFrame(rows)
    orders = orders.rename(columns={"channel": "acquisition_channel"})
    orders.loc[orders.sample(120, random_state=SEED + 5).index, "net_revenue"] = np.nan
    orders_dirty = pd.concat(
        [orders, orders.sample(180, random_state=SEED + 6)], ignore_index=True
    )
    return orders_dirty


def build_web_events(
    customers: pd.DataFrame, campaigns: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    unique_customers = customers.drop_duplicates(subset=["customer_id"])
    events_per_customer = rng.poisson(lam=12, size=len(unique_customers)) + 1

    event_types = [
        "page_view",
        "product_view",
        "add_to_cart",
        "checkout",
        "purchase",
        "login",
        "search",
    ]
    source_types = ["Organic", "Paid Search", "Social", "Email", "Referral"]
    campaign_ids = campaigns["campaign_id"].tolist() + [None] * 6

    rows = []
    event_id = 500000
    for cust, count in zip(unique_customers["customer_id"].values, events_per_customer):
        base_day = int(rng.integers(0, 700))
        for _ in range(int(count)):
            day_offset = int(base_day + rng.integers(0, 40))
            ts = pd.Timestamp("2024-01-01") + pd.Timedelta(
                days=day_offset,
                hours=int(rng.integers(0, 24)),
                minutes=int(rng.integers(0, 60)),
            )
            ev = event_types[int(rng.integers(0, len(event_types)))]
            rows.append(
                {
                    "event_id": event_id,
                    "customer_id": cust,
                    "event_ts": ts,
                    "event_name": ev,
                    "session_id": f"S{int(rng.integers(10_000_000, 99_999_999))}",
                    "device_type": _weighted_choice(
                        rng, ["Mobile", "Desktop", "Tablet"], [0.61, 0.34, 0.05], 1
                    )[0],
                    "traffic_source": source_types[
                        int(rng.integers(0, len(source_types)))
                    ],
                    "campaign_id": campaign_ids[
                        int(rng.integers(0, len(campaign_ids)))
                    ],
                    "is_conversion_event": 1 if ev in {"checkout", "purchase"} else 0,
                }
            )
            event_id += 1

    web = pd.DataFrame(rows)
    web.loc[web.sample(95, random_state=SEED + 7).index, "traffic_source"] = np.nan
    return web


def build_support_tickets(
    customers: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    unique_customers = customers.drop_duplicates(subset=["customer_id"])
    ticket_customers = unique_customers.sample(frac=0.36, random_state=SEED + 8)
    ticket_counts = rng.poisson(lam=1.7, size=len(ticket_customers)) + 1

    rows = []
    ticket_id = 600000
    for cust, cnt in zip(ticket_customers["customer_id"].values, ticket_counts):
        for _ in range(int(cnt)):
            created = pd.Timestamp("2024-01-01") + pd.Timedelta(
                days=int(rng.integers(0, 710)), hours=int(rng.integers(0, 24))
            )
            resolution_hours = float(np.clip(rng.gamma(shape=2.2, scale=14.0), 1, 180))
            resolved = created + pd.Timedelta(hours=resolution_hours)
            sat = int(np.clip(round(rng.normal(3.8, 1.0)), 1, 5))
            rows.append(
                {
                    "ticket_id": ticket_id,
                    "customer_id": cust,
                    "created_at": created,
                    "resolved_at": resolved,
                    "issue_type": _weighted_choice(
                        rng,
                        ["Billing", "Technical", "Delivery", "Account", "Refund"],
                        [0.26, 0.30, 0.16, 0.14, 0.14],
                        1,
                    )[0],
                    "severity": _weighted_choice(
                        rng, ["Low", "Medium", "High"], [0.46, 0.39, 0.15], 1
                    )[0],
                    "channel": _weighted_choice(
                        rng, ["Email", "Chat", "Phone"], [0.44, 0.36, 0.20], 1
                    )[0],
                    "satisfaction_score": sat,
                    "is_escalated": 1 if rng.random() < 0.19 else 0,
                    "resolution_hours": round(resolution_hours, 2),
                }
            )
            ticket_id += 1

    tickets = pd.DataFrame(rows)
    tickets = pd.concat(
        [tickets, tickets.sample(55, random_state=SEED + 9)], ignore_index=True
    )
    tickets.loc[
        tickets.sample(70, random_state=SEED + 10).index, "satisfaction_score"
    ] = np.nan
    return tickets


def build_churn_signals(
    customers: pd.DataFrame,
    subscriptions: pd.DataFrame,
    support: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    base = customers.drop_duplicates(subset=["customer_id"])[["customer_id"]].copy()

    support_30d = (
        support.groupby("customer_id")["ticket_id"]
        .count()
        .rename("support_contacts_30d")
    )
    sub_status = subscriptions.drop_duplicates(subset=["customer_id"], keep="last")[
        ["customer_id", "status"]
    ]
    base = base.merge(support_30d, on="customer_id", how="left").merge(
        sub_status, on="customer_id", how="left"
    )
    base["support_contacts_30d"] = base["support_contacts_30d"].fillna(0)

    base["days_since_last_activity"] = rng.integers(1, 160, size=len(base))
    base["payment_failures"] = rng.poisson(0.5, size=len(base))
    base["last_nps_score"] = np.clip(
        np.round(rng.normal(38, 26, size=len(base))), -50, 100
    ).astype(int)

    raw_risk = (
        0.0035 * base["days_since_last_activity"]
        + 0.12 * base["payment_failures"]
        + 0.03 * base["support_contacts_30d"]
        + np.where(base["status"].eq("Cancelled"), 0.18, 0.0)
        + np.where(base["last_nps_score"] < 0, 0.12, 0.0)
    )
    base["risk_score"] = np.clip(raw_risk + rng.normal(0, 0.08, len(base)), 0, 1)
    base["churn_flag"] = (base["risk_score"] > 0.55).astype(int)
    base["signal_date"] = pd.Timestamp("2025-12-31")

    signals = base[
        [
            "customer_id",
            "signal_date",
            "days_since_last_activity",
            "payment_failures",
            "last_nps_score",
            "support_contacts_30d",
            "risk_score",
            "churn_flag",
        ]
    ]
    return signals


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(SEED)

    customers = build_customers(rng)
    subscriptions = build_subscriptions(customers, rng)
    campaigns = build_campaigns(rng)
    orders = build_orders(customers, campaigns, rng)
    web_events = build_web_events(customers, campaigns, rng)
    support_tickets = build_support_tickets(customers, rng)
    churn_signals = build_churn_signals(customers, subscriptions, support_tickets, rng)

    customers.to_csv(raw_dir / "customers.csv", index=False)
    subscriptions.to_csv(raw_dir / "subscriptions.csv", index=False)
    campaigns.to_csv(raw_dir / "campaigns.csv", index=False)
    orders.to_csv(raw_dir / "orders.csv", index=False)
    web_events.to_csv(raw_dir / "web_events.csv", index=False)
    support_tickets.to_csv(raw_dir / "support_tickets.csv", index=False)
    churn_signals.to_csv(raw_dir / "churn_signals.csv", index=False)

    print("Raw synthetic data generated in data/raw")


if __name__ == "__main__":
    main()
