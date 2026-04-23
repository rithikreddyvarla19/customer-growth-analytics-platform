WITH session_events AS (
    SELECT
        session_id,
        MAX(CASE WHEN event_name = 'page_view' THEN 1 ELSE 0 END) AS saw_page,
        MAX(CASE WHEN event_name = 'product_view' THEN 1 ELSE 0 END) AS saw_product,
        MAX(CASE WHEN event_name = 'add_to_cart' THEN 1 ELSE 0 END) AS add_to_cart,
        MAX(CASE WHEN event_name = 'checkout' THEN 1 ELSE 0 END) AS checkout,
        MAX(CASE WHEN event_name = 'purchase' THEN 1 ELSE 0 END) AS purchase,
        MAX(traffic_source) AS traffic_source,
        MAX(device_type) AS device_type
    FROM web_events
    GROUP BY 1
)
SELECT
    traffic_source,
    device_type,
    COUNT(*) AS sessions,
    SUM(saw_page) AS page_view_sessions,
    SUM(saw_product) AS product_view_sessions,
    SUM(add_to_cart) AS add_to_cart_sessions,
    SUM(checkout) AS checkout_sessions,
    SUM(purchase) AS purchase_sessions,
    ROUND(1.0 * SUM(add_to_cart) / NULLIF(SUM(saw_product), 0), 4) AS cart_rate,
    ROUND(1.0 * SUM(checkout) / NULLIF(SUM(add_to_cart), 0), 4) AS checkout_rate,
    ROUND(1.0 * SUM(purchase) / NULLIF(SUM(checkout), 0), 4) AS purchase_rate
FROM session_events
GROUP BY 1, 2
ORDER BY sessions DESC;
