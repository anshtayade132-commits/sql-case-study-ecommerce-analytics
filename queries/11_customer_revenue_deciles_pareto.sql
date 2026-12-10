-- Query 11: Customer revenue concentration (Pareto analysis)
-- Level: Advanced
-- Business question: How dependent is revenue on the best customers? What share comes from the top 10% and top 20%?
-- Concepts: NTILE(), window function over an aggregate, cumulative share
WITH customer_revenue AS (
    SELECT o.customer_id, SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
),
deciles AS (
    SELECT customer_id, revenue,
           NTILE(10) OVER (ORDER BY revenue DESC) AS decile
    FROM customer_revenue
)
SELECT
    decile,
    COUNT(*)                                                               AS customers,
    ROUND(SUM(revenue), 0)                                                 AS revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM customer_revenue), 1) AS share_pct,
    ROUND(100.0 * SUM(SUM(revenue)) OVER (ORDER BY decile)
          / (SELECT SUM(revenue) FROM customer_revenue), 1)                AS cumulative_share_pct
FROM deciles
GROUP BY decile
ORDER BY decile;
