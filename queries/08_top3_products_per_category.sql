-- Query 08: Top 3 products in every category
-- Level: Intermediate
-- Business question: What are the hero products in each category that merchandising should protect and promote?
-- Concepts: ROW_NUMBER() OVER (PARTITION BY ...), filtering on a window result with a CTE
WITH product_revenue AS (
    SELECT p.category, p.product_name,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM order_items oi
    JOIN orders   o ON o.order_id   = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category, p.product_name
),
ranked AS (
    SELECT category, product_name, revenue,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank_in_category,
           100.0 * revenue / SUM(revenue) OVER (PARTITION BY category)     AS share_of_category_pct
    FROM product_revenue
)
SELECT category, rank_in_category, product_name,
       ROUND(revenue, 0) AS revenue,
       ROUND(share_of_category_pct, 1) AS share_of_category_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;
