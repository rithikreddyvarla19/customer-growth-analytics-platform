WITH monthly_orders AS (
    SELECT
        strftime('%Y-%m-01', order_date) AS month,
        COUNT(DISTINCT customer_id) AS monthly_active_customers,
        COUNT(order_id) AS order_count,
        SUM(net_revenue) AS monthly_revenue,
        AVG(net_revenue) AS average_order_value
    FROM orders
    GROUP BY 1
),
new_customers AS (
    SELECT
        strftime('%Y-%m-01', signup_date) AS month,
        COUNT(DISTINCT customer_id) AS new_customers
    FROM customers
    GROUP BY 1
),
monthly_churn AS (
    SELECT
        strftime('%Y-%m-01', COALESCE(end_date, start_date)) AS month,
        SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS churned_subscriptions,
        COUNT(subscription_id) AS total_subscriptions
    FROM subscriptions
    GROUP BY 1
)
SELECT
    mo.month,
    mo.monthly_active_customers,
    nc.new_customers,
    mo.order_count,
    ROUND(mo.monthly_revenue, 2) AS monthly_revenue,
    ROUND(mo.average_order_value, 2) AS average_order_value,
    CASE WHEN mc.total_subscriptions > 0
        THEN ROUND(1.0 * mc.churned_subscriptions / mc.total_subscriptions, 4)
        ELSE 0
    END AS churn_rate
FROM monthly_orders mo
LEFT JOIN new_customers nc ON mo.month = nc.month
LEFT JOIN monthly_churn mc ON mo.month = mc.month
ORDER BY mo.month;
