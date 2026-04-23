WITH orders_geo AS (
    SELECT
        c.country,
        c.state,
        o.device_type,
        c.acquisition_channel,
        COUNT(o.order_id) AS orders,
        SUM(o.net_revenue) AS revenue,
        AVG(o.net_revenue) AS avg_order_value
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY 1, 2, 3, 4
)
SELECT
    country,
    state,
    device_type,
    acquisition_channel,
    orders,
    ROUND(revenue, 2) AS revenue,
    ROUND(avg_order_value, 2) AS avg_order_value,
    RANK() OVER (PARTITION BY country ORDER BY revenue DESC) AS revenue_rank_in_country
FROM orders_geo
ORDER BY revenue DESC;
