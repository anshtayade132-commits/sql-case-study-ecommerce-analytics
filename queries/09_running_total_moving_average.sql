-- Query 09: Cumulative revenue and 3-month moving average
-- Level: Intermediate
-- Business question: What is the underlying revenue trend once monthly noise and seasonality are smoothed out?
-- Concepts: running SUM and moving AVG with window frames (ROWS BETWEEN)
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS month,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue, 0)                                                                   AS revenue,
    ROUND(SUM(revenue) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 0) AS cumulative_revenue,
    ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)         AS moving_avg_3m
FROM monthly
ORDER BY month;
