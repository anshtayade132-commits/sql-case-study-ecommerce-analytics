-- Query 07: Month-over-month and year-over-year revenue growth
-- Level: Intermediate
-- Business question: Are we growing after removing seasonality? Compare each month with last month and with the same month last year.
-- Concepts: CTE, LAG() window function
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
    ROUND(revenue, 0)                                                              AS revenue,
    ROUND(100.0 * (revenue - LAG(revenue, 1)  OVER (ORDER BY month))
          / LAG(revenue, 1)  OVER (ORDER BY month), 1)                             AS mom_growth_pct,
    ROUND(100.0 * (revenue - LAG(revenue, 12) OVER (ORDER BY month))
          / LAG(revenue, 12) OVER (ORDER BY month), 1)                             AS yoy_growth_pct
FROM monthly
ORDER BY month;
