-- Query 01: Monthly revenue, orders and average order value
-- Level: Beginner
-- Business question: How is the business growing month by month, and is growth coming from more orders or bigger baskets?
-- Concepts: JOIN, GROUP BY, COUNT(DISTINCT), date functions
SELECT
    strftime('%Y-%m', o.order_date)                                   AS month,
    COUNT(DISTINCT o.order_id)                                        AS orders,
    ROUND(SUM(oi.quantity * oi.unit_price), 0)                        AS revenue,
    ROUND(SUM(oi.quantity * oi.unit_price) * 1.0
          / COUNT(DISTINCT o.order_id), 0)                            AS avg_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY month
ORDER BY month;
