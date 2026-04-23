-- SQLite schema for analytics-ready processed tables

DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    signup_date TEXT,
    country TEXT,
    state TEXT,
    city TEXT,
    acquisition_channel TEXT,
    device_preference TEXT,
    age_group TEXT
);

DROP TABLE IF EXISTS subscriptions;
CREATE TABLE subscriptions (
    subscription_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    plan_type TEXT,
    start_date TEXT,
    end_date TEXT,
    status TEXT,
    monthly_fee REAL,
    billing_cycle TEXT,
    auto_renew TEXT,
    cancel_reason TEXT
);

DROP TABLE IF EXISTS campaigns;
CREATE TABLE campaigns (
    campaign_id INTEGER PRIMARY KEY,
    campaign_name TEXT,
    channel TEXT,
    start_date TEXT,
    end_date TEXT,
    spend REAL,
    target_segment TEXT,
    impressions INTEGER,
    clicks INTEGER,
    conversions INTEGER,
    attributed_revenue REAL
);

DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date TEXT,
    order_amount REAL,
    discount_amount REAL,
    net_revenue REAL,
    product_category TEXT,
    payment_method TEXT,
    campaign_id INTEGER,
    acquisition_channel TEXT,
    device_type TEXT
);

DROP TABLE IF EXISTS web_events;
CREATE TABLE web_events (
    event_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    event_ts TEXT,
    event_name TEXT,
    session_id TEXT,
    device_type TEXT,
    traffic_source TEXT,
    campaign_id INTEGER,
    is_conversion_event INTEGER
);

DROP TABLE IF EXISTS support_tickets;
CREATE TABLE support_tickets (
    ticket_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    created_at TEXT,
    resolved_at TEXT,
    issue_type TEXT,
    severity TEXT,
    channel TEXT,
    satisfaction_score REAL,
    is_escalated INTEGER,
    resolution_hours REAL
);

DROP TABLE IF EXISTS churn_signals;
CREATE TABLE churn_signals (
    customer_id INTEGER,
    signal_date TEXT,
    days_since_last_activity INTEGER,
    payment_failures INTEGER,
    last_nps_score INTEGER,
    support_contacts_30d REAL,
    risk_score REAL,
    churn_flag INTEGER
);

DROP TABLE IF EXISTS customer_360;
CREATE TABLE customer_360 (
    customer_id INTEGER PRIMARY KEY,
    signup_date TEXT,
    country TEXT,
    state TEXT,
    city TEXT,
    acquisition_channel TEXT,
    device_preference TEXT,
    age_group TEXT,
    total_orders REAL,
    total_revenue REAL,
    avg_order_value REAL,
    last_order_date TEXT,
    subscription_status TEXT,
    current_plan TEXT,
    monthly_fee REAL,
    auto_renew TEXT,
    support_tickets REAL,
    avg_ticket_satisfaction REAL,
    avg_resolution_hours REAL,
    risk_score REAL,
    churn_flag REAL
);
