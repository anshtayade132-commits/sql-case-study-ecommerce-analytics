-- Query 16: Customer acquisition cost and return on marketing spend by channel
-- Level: Advanced
-- Business question: Which channels are worth the money? Compare CAC with the gross profit each channel's customers have produced.
-- Concepts: joining three independent aggregates (CTEs), unit economics (CAC, profit per customer, return on spend)
-- Note: spend covers 2024-01 to 2025-12. Profit is lifetime profit to 2025-12-31, so recent customers have had less time to earn.
WITH spend AS (
    SELECT channel, SUM(spend) AS total_spend
    FROM marketing_spend
    GROUP BY channel
),
signups AS (
    SELECT acquisition_channel AS channel, COUNT(*) AS customers
    FROM customers
    GROUP BY acquisition_channel
),
profit AS (
    SELECT c.acquisition_channel AS channel,
           SUM(oi.quantity * oi.unit_price)                       AS revenue,
           SUM(oi.quantity * (oi.unit_price - p.unit_cost))       AS gross_profit
    FROM customers c
    JOIN orders      o  ON o.customer_id = c.customer_id AND o.status = 'completed'
    JOIN order_items oi ON oi.order_id   = o.order_id
    JOIN products    p  ON p.product_id  = oi.product_id
    GROUP BY c.acquisition_channel
)
SELECT
    s.channel,
    g.customers,
    ROUND(s.total_spend, 0)                           AS marketing_spend,
    ROUND(s.total_spend / g.customers, 0)             AS cac,
    ROUND(pr.revenue / g.customers, 0)                AS revenue_per_customer,
    ROUND(pr.gross_profit / g.customers, 0)           AS gross_profit_per_customer,
    ROUND(pr.gross_profit / s.total_spend, 2)         AS gross_profit_per_rupee_spent
FROM spend s
JOIN signups g ON g.channel = s.channel
JOIN profit pr ON pr.channel = s.channel
ORDER BY gross_profit_per_rupee_spent DESC;
