-- Query 10: How long do customers wait between orders?
-- Level: Intermediate
-- Business question: What is the natural repurchase cycle, so that win-back and reminder campaigns can be timed correctly?
-- Concepts: ROW_NUMBER(), LAG() with PARTITION BY, date arithmetic with julianday()
WITH seq AS (
    SELECT
        customer_id,
        order_date,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS order_no,
        LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS prev_order_date
    FROM orders
    WHERE status = 'completed'
)
SELECT
    order_no,
    COUNT(*)                                                                   AS orders,
    ROUND(AVG(julianday(order_date) - julianday(prev_order_date)), 1)          AS avg_days_since_previous_order
FROM seq
WHERE order_no BETWEEN 2 AND 6
GROUP BY order_no
ORDER BY order_no;
