WITH customer_revenue AS (
    SELECT
        c.customer_id,
        c.acquisition_channel,
        c.country,
        c.device_preference,
        COALESCE(SUM(o.net_revenue), 0) AS total_revenue,
        COALESCE(COUNT(o.order_id), 0) AS total_orders,
        COALESCE(MAX(cs.risk_score), 0) AS max_risk_score,
        COALESCE(MAX(cs.churn_flag), 0) AS churn_flag
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN churn_signals cs ON c.customer_id = cs.customer_id
    GROUP BY 1, 2, 3, 4
),
scored_segments AS (
    SELECT
        customer_id,
        acquisition_channel,
        country,
        device_preference,
        total_revenue,
        total_orders,
        max_risk_score,
        churn_flag,
        NTILE(4) OVER (ORDER BY total_revenue DESC) AS revenue_quartile
    FROM customer_revenue
)
SELECT
    CASE
        WHEN revenue_quartile = 1 AND churn_flag = 0 THEN 'High Value Loyal'
        WHEN revenue_quartile IN (1, 2) AND churn_flag = 1 THEN 'At Risk High Value'
        WHEN revenue_quartile IN (3, 4) AND churn_flag = 0 THEN 'Growth Potential'
        ELSE 'Low Value / High Risk'
    END AS segment,
    acquisition_channel,
    country,
    device_preference,
    COUNT(*) AS customers,
    ROUND(AVG(total_revenue), 2) AS avg_revenue,
    ROUND(AVG(total_orders), 2) AS avg_orders,
    ROUND(AVG(max_risk_score), 3) AS avg_risk
FROM scored_segments
GROUP BY 1, 2, 3, 4
ORDER BY customers DESC;
