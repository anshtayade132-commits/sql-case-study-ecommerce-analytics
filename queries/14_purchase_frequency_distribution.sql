-- Query 14: Purchase frequency distribution
-- Level: Intermediate
-- Business question: What share of buyers purchase only once, and how much revenue do repeat buyers contribute?
-- Concepts: nested aggregation, CASE bucketing, share of total with a window function
WITH customer_orders AS (
    SELECT o.customer_id,
           COUNT(DISTINCT o.order_id)          AS orders,
           SUM(oi.quantity * oi.unit_price)    AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
)
SELECT
    CASE WHEN orders >= 5 THEN '5+ orders' ELSE orders || ' order' || CASE WHEN orders > 1 THEN 's' ELSE '' END END AS frequency_bucket,
    COUNT(*)                                                         AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS pct_of_customers,
    ROUND(SUM(revenue), 0)                                           AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)       AS pct_of_revenue
FROM customer_orders
GROUP BY MIN(orders, 5)
ORDER BY MIN(orders, 5);
