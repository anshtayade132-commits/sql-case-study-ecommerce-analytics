-- Query 02: Top 10 products by revenue, with gross margin
-- Level: Beginner
-- Business question: Which products drive revenue, and are they also the ones that make money?
-- Concepts: multi-table JOIN, calculated columns, ORDER BY / LIMIT
SELECT
    p.product_name,
    p.category,
    SUM(oi.quantity)                                                   AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 0)                         AS revenue,
    ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost)), 0)         AS gross_profit,
    ROUND(100.0 * SUM(oi.quantity * (oi.unit_price - p.unit_cost))
          / SUM(oi.quantity * oi.unit_price), 1)                       AS margin_pct
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;
