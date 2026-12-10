-- Query 05: Signed-up customers who never completed a purchase
-- Level: Intermediate
-- Business question: Which acquisition channels bring in sign-ups that never convert?
-- Concepts: anti-join (LEFT JOIN ... IS NULL), subquery, conditional aggregation
SELECT
    c.acquisition_channel,
    COUNT(*)                                                           AS signups,
    SUM(CASE WHEN b.customer_id IS NULL THEN 1 ELSE 0 END)             AS never_purchased,
    ROUND(100.0 * SUM(CASE WHEN b.customer_id IS NULL THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                               AS never_purchased_pct
FROM customers c
LEFT JOIN (
    SELECT DISTINCT customer_id FROM orders WHERE status = 'completed'
) b ON b.customer_id = c.customer_id
GROUP BY c.acquisition_channel
ORDER BY never_purchased_pct DESC;
