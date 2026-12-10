-- Query 17: Products frequently bought together (market basket analysis)
-- Level: Advanced
-- Business question: Which product pairs should be bundled, cross-sold on the product page or placed together in recommendations?
-- Concepts: self-join on order_items, support / confidence / lift
WITH basket AS (
    SELECT DISTINCT oi.order_id, oi.product_id
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status = 'completed'
),
totals AS (SELECT COUNT(DISTINCT order_id) AS total_orders FROM basket),
product_orders AS (
    SELECT product_id, COUNT(*) AS orders_with_product FROM basket GROUP BY product_id
),
pairs AS (
    SELECT a.product_id AS product_a, b.product_id AS product_b, COUNT(*) AS orders_together
    FROM basket a
    JOIN basket b ON a.order_id = b.order_id AND a.product_id < b.product_id
    GROUP BY a.product_id, b.product_id
    HAVING COUNT(*) >= 15
)
SELECT
    pa.product_name                                                                  AS product_a,
    pb.product_name                                                                  AS product_b,
    p.orders_together,
    ROUND(100.0 * p.orders_together / poa.orders_with_product, 1)                    AS pct_of_a_orders_with_b,
    ROUND(1.0 * p.orders_together * t.total_orders
          / (poa.orders_with_product * pob.orders_with_product), 1)                  AS lift
FROM pairs p
JOIN products pa        ON pa.product_id  = p.product_a
JOIN products pb        ON pb.product_id  = p.product_b
JOIN product_orders poa ON poa.product_id = p.product_a
JOIN product_orders pob ON pob.product_id = p.product_b
CROSS JOIN totals t
ORDER BY p.orders_together DESC
LIMIT 10;
