-- Query 04: Revenue by city and acquisition channel (pivot)
-- Level: Intermediate
-- Business question: Where does revenue come from geographically, and which channels matter in each city?
-- Concepts: pivoting with CASE, multi-table JOIN, share of total with a window function
SELECT
    c.city,
    ROUND(SUM(CASE WHEN c.acquisition_channel = 'Organic Search' THEN oi.quantity * oi.unit_price END), 0) AS organic_search,
    ROUND(SUM(CASE WHEN c.acquisition_channel = 'Paid Search'    THEN oi.quantity * oi.unit_price END), 0) AS paid_search,
    ROUND(SUM(CASE WHEN c.acquisition_channel = 'Paid Social'    THEN oi.quantity * oi.unit_price END), 0) AS paid_social,
    ROUND(SUM(CASE WHEN c.acquisition_channel = 'Referral'       THEN oi.quantity * oi.unit_price END), 0) AS referral,
    ROUND(SUM(CASE WHEN c.acquisition_channel = 'Influencer'     THEN oi.quantity * oi.unit_price END), 0) AS influencer,
    ROUND(SUM(oi.quantity * oi.unit_price), 0)                                                             AS total_revenue,
    ROUND(100.0 * SUM(oi.quantity * oi.unit_price)
          / SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 1)                                              AS share_of_total_pct
FROM customers c
JOIN orders      o  ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
WHERE o.status = 'completed'
GROUP BY c.city
ORDER BY total_revenue DESC;
