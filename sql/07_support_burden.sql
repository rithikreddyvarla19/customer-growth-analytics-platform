WITH support_summary AS (
    SELECT
        strftime('%Y-%m-01', created_at) AS month,
        COUNT(ticket_id) AS tickets,
        AVG(satisfaction_score) AS avg_satisfaction,
        AVG(resolution_hours) AS avg_resolution_hours,
        AVG(is_escalated) AS escalation_rate
    FROM support_tickets
    GROUP BY 1
),
revenue_summary AS (
    SELECT
        strftime('%Y-%m-01', order_date) AS month,
        SUM(net_revenue) AS revenue
    FROM orders
    GROUP BY 1
)
SELECT
    s.month,
    s.tickets,
    ROUND(s.avg_satisfaction, 2) AS avg_satisfaction,
    ROUND(s.avg_resolution_hours, 2) AS avg_resolution_hours,
    ROUND(s.escalation_rate, 4) AS escalation_rate,
    ROUND(r.revenue, 2) AS revenue,
    ROUND(1.0 * s.tickets / NULLIF(r.revenue, 0), 4) AS ticket_burden_per_revenue
FROM support_summary s
LEFT JOIN revenue_summary r ON s.month = r.month
ORDER BY s.month;
