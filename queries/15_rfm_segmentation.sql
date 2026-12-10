-- Query 15: RFM customer segmentation
-- Level: Advanced
-- Business question: Which customer segments should get VIP treatment, win-back offers or a second-order nudge?
-- Concepts: Recency/Frequency/Monetary scoring, NTILE(), CASE segmentation, CTE chain
-- Reference date for recency: 2025-12-31.
WITH base AS (
    SELECT o.customer_id,
           julianday('2025-12-31') - julianday(MAX(o.order_date)) AS recency_days,
           COUNT(DISTINCT o.order_id)                             AS frequency,
           SUM(oi.quantity * oi.unit_price)                       AS monetary
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
),
scored AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY recency_days DESC) AS r_score,      -- 4 = most recent
           CASE WHEN frequency >= 4 THEN 4 WHEN frequency = 3 THEN 3
                WHEN frequency = 2 THEN 2 ELSE 1 END  AS f_score,
           NTILE(4) OVER (ORDER BY monetary)          AS m_score       -- 4 = highest spend
    FROM base
),
segmented AS (
    SELECT *,
           CASE WHEN r_score >= 3 AND f_score >= 3 THEN '1 Champions'
                WHEN r_score <= 2 AND f_score >= 3 THEN '2 At-risk loyal'
                WHEN r_score >= 3 AND f_score = 2  THEN '3 Potential loyalists'
                WHEN r_score >= 3 AND f_score = 1  THEN '4 Recent one-time buyers'
                ELSE '5 Lapsed / low engagement' END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                                    AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS pct_of_customers,
    ROUND(SUM(monetary), 0)                                     AS revenue,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS pct_of_revenue,
    ROUND(AVG(monetary), 0)                                     AS avg_spend,
    ROUND(AVG(recency_days), 0)                                 AS avg_days_since_last_order
FROM segmented
GROUP BY segment
ORDER BY segment;
