-- Query 13: 90-day repeat purchase rate by acquisition channel
-- Level: Advanced
-- Business question: Which channels bring customers who actually come back, not just buy once?
-- Concepts: CTEs, self-join on orders, conditional MAX flag, observation-window control
-- Note: only customers whose first order is at least 90 days before the end of the data are included.
WITH first_order AS (
    SELECT customer_id, MIN(order_date) AS first_date
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
    HAVING MIN(order_date) <= '2025-10-02'
),
repeat_flag AS (
    SELECT f.customer_id,
           MAX(CASE WHEN julianday(o.order_date) - julianday(f.first_date) BETWEEN 1 AND 90
                    THEN 1 ELSE 0 END) AS repeated
    FROM first_order f
    JOIN orders o ON o.customer_id = f.customer_id AND o.status = 'completed'
    GROUP BY f.customer_id
)
SELECT
    c.acquisition_channel,
    COUNT(*)                                          AS first_time_buyers,
    SUM(r.repeated)                                   AS repeat_buyers_90d,
    ROUND(100.0 * SUM(r.repeated) / COUNT(*), 1)      AS repeat_rate_90d_pct
FROM repeat_flag r
JOIN customers c ON c.customer_id = r.customer_id
GROUP BY c.acquisition_channel
ORDER BY repeat_rate_90d_pct DESC;
