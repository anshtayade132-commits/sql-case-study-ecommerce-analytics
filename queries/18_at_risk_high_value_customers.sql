-- Query 18: At-risk high-value customers (win-back list)
-- Level: Advanced
-- Business question: Which proven repeat customers have gone quiet for 90+ days and should be contacted first?
-- Concepts: CTE, HAVING, date arithmetic, COUNT(*) OVER () to report the size of the whole list
-- Reference date: 2025-12-31.
WITH customer_summary AS (
    SELECT o.customer_id,
           COUNT(DISTINCT o.order_id)                          AS orders,
           SUM(oi.quantity * oi.unit_price)                    AS revenue,
           MAX(o.order_date)                                   AS last_order_date
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
    HAVING COUNT(DISTINCT o.order_id) >= 2
)
SELECT
    cs.customer_id,
    c.city,
    c.acquisition_channel,
    cs.orders,
    ROUND(cs.revenue, 0)                                              AS lifetime_revenue,
    cs.last_order_date,
    CAST(julianday('2025-12-31') - julianday(cs.last_order_date) AS INTEGER) AS days_since_last_order,
    COUNT(*) OVER ()                                                  AS total_customers_on_list
FROM customer_summary cs
JOIN customers c ON c.customer_id = cs.customer_id
WHERE julianday('2025-12-31') - julianday(cs.last_order_date) > 90
ORDER BY cs.revenue DESC
LIMIT 20;
