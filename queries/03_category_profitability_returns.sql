-- Query 03: Category profitability after returns
-- Level: Intermediate
-- Business question: Which categories look good on revenue but lose their profit once returns are counted?
-- Concepts: CTE, LEFT JOIN, conditional aggregation with CASE
WITH sold AS (
    SELECT p.category, oi.order_item_id, oi.quantity, oi.unit_price, p.unit_cost
    FROM order_items oi
    JOIN orders   o ON o.order_id   = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'completed'
)
SELECT
    s.category,
    ROUND(SUM(s.quantity * s.unit_price), 0)                                         AS revenue,
    ROUND(100.0 * SUM(s.quantity * (s.unit_price - s.unit_cost))
          / SUM(s.quantity * s.unit_price), 1)                                       AS margin_pct,
    ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 1)                                  AS return_rate_pct,
    ROUND(SUM(CASE WHEN r.return_id IS NULL
                   THEN s.quantity * (s.unit_price - s.unit_cost) ELSE 0 END), 0)    AS profit_after_returns,
    ROUND(100.0 * SUM(CASE WHEN r.return_id IS NULL
                           THEN s.quantity * (s.unit_price - s.unit_cost) ELSE 0 END)
          / SUM(s.quantity * s.unit_price), 1)                                       AS margin_after_returns_pct
FROM sold s
LEFT JOIN returns r ON r.order_item_id = s.order_item_id
GROUP BY s.category
ORDER BY profit_after_returns DESC;
