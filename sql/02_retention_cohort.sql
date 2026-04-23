WITH first_signup AS (
    SELECT
        customer_id,
        strftime('%Y-%m-01', signup_date) AS cohort_month
    FROM customers
),
activity AS (
    SELECT
        o.customer_id,
        strftime('%Y-%m-01', o.order_date) AS activity_month
    FROM orders o
    GROUP BY o.customer_id, strftime('%Y-%m-01', o.order_date)
),
cohort_activity AS (
    SELECT
        f.cohort_month,
        a.activity_month,
        ((CAST(strftime('%Y', a.activity_month) AS INTEGER) - CAST(strftime('%Y', f.cohort_month) AS INTEGER)) * 12)
        + (CAST(strftime('%m', a.activity_month) AS INTEGER) - CAST(strftime('%m', f.cohort_month) AS INTEGER)) AS month_number,
        COUNT(DISTINCT a.customer_id) AS active_customers
    FROM first_signup f
    JOIN activity a ON f.customer_id = a.customer_id
    WHERE a.activity_month >= f.cohort_month
    GROUP BY 1, 2, 3
),
cohort_size AS (
    SELECT
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_customers
    FROM first_signup
    GROUP BY 1
)
SELECT
    ca.cohort_month,
    ca.activity_month,
    ca.month_number,
    cs.cohort_customers,
    ca.active_customers,
    ROUND(1.0 * ca.active_customers / cs.cohort_customers, 4) AS retention_rate
FROM cohort_activity ca
JOIN cohort_size cs USING (cohort_month)
WHERE ca.month_number BETWEEN 0 AND 12
ORDER BY ca.cohort_month, ca.month_number;
