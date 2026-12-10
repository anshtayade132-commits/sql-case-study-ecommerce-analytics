-- Query 06: Cancellation rate and cancelled value by payment method
-- Level: Intermediate
-- Business question: Is any payment method causing a disproportionate share of cancellations, and how much revenue is at stake?
-- Concepts: CTE, conditional aggregation, rates
WITH order_value AS (
    SELECT order_id, SUM(quantity * unit_price) AS value
    FROM order_items
    GROUP BY order_id
)
SELECT
    o.payment_method,
    COUNT(*)                                                                    AS orders,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END)                     AS cancelled_orders,
    ROUND(100.0 * SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                                        AS cancel_rate_pct,
    ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN v.value ELSE 0 END), 0)     AS cancelled_value
FROM orders o
JOIN order_value v ON v.order_id = o.order_id
GROUP BY o.payment_method
ORDER BY cancel_rate_pct DESC;
