-- Query 12: Monthly cohort retention matrix
-- Level: Advanced
-- Business question: Of the customers who made their first purchase in a given month, what share come back 1, 2, 3 and 6 months later?
-- Concepts: multi-step CTEs, cohort definition, month arithmetic, retention percentages
-- Note: a cell is NULL when that month has not happened yet for the cohort (data ends 2025-12-31).
WITH first_order AS (
    SELECT customer_id, strftime('%Y-%m', MIN(order_date)) AS cohort_month
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT customer_id, strftime('%Y-%m', order_date) AS activity_month
    FROM orders
    WHERE status = 'completed'
),
joined AS (
    SELECT f.cohort_month, a.customer_id,
           (CAST(substr(a.activity_month, 1, 4) AS INTEGER) - CAST(substr(f.cohort_month, 1, 4) AS INTEGER)) * 12
         + (CAST(substr(a.activity_month, 6, 2) AS INTEGER) - CAST(substr(f.cohort_month, 6, 2) AS INTEGER)) AS month_number
    FROM first_order f
    JOIN activity a ON a.customer_id = f.customer_id
),
counts AS (
    SELECT cohort_month,
           COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_id END) AS cohort_size,
           COUNT(DISTINCT CASE WHEN month_number = 1 THEN customer_id END) AS m1,
           COUNT(DISTINCT CASE WHEN month_number = 2 THEN customer_id END) AS m2,
           COUNT(DISTINCT CASE WHEN month_number = 3 THEN customer_id END) AS m3,
           COUNT(DISTINCT CASE WHEN month_number = 6 THEN customer_id END) AS m6
    FROM joined
    GROUP BY cohort_month
)
SELECT
    cohort_month,
    cohort_size,
    CASE WHEN cohort_month <= '2025-11' THEN ROUND(100.0 * m1 / cohort_size, 1) END AS month_1_pct,
    CASE WHEN cohort_month <= '2025-10' THEN ROUND(100.0 * m2 / cohort_size, 1) END AS month_2_pct,
    CASE WHEN cohort_month <= '2025-09' THEN ROUND(100.0 * m3 / cohort_size, 1) END AS month_3_pct,
    CASE WHEN cohort_month <= '2025-06' THEN ROUND(100.0 * m6 / cohort_size, 1) END AS month_6_pct
FROM counts
ORDER BY cohort_month;
