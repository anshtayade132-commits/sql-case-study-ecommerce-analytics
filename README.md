# SQL Case Study: E-commerce Analytics (ShopKart)

18 business questions answered in SQL on a synthetic e-commerce database. Each query has a stated business question,
the SQL, the real output and an insight with a recommended action. Built as a portfolio project for business analyst and data analyst roles.

**Live portfolio page:** open `index.html` (or host it with GitHub Pages) | **Full write-up:** [`docs/insights.md`](docs/insights.md)

> ShopKart is a fictional Indian online retailer. The database is synthetic, generated with a fixed random seed
> (`scripts/generate_data.py`), so every result in this repo is reproducible.

## Key findings

1. **Fix the profit mix.** Electronics is 34% of revenue but about 9% of profit after returns. Fashion earns about 46% of profit, but returns (17.6%) cut its margin from 40.6% to 33.7%.
2. **Reduce COD cancellations.** Cash on delivery cancels at 16.1% versus 3.0% for UPI, and drives 57% of all cancellations. Halving it would recover about INR 298K over two years.
3. **Reallocate marketing spend.** Influencer (0.49) and Paid Social (0.79) return less gross profit than they cost per rupee, while Referral (4.01) and Organic Search (10.02) return far more. Referral customers repeat 3.1x more often than Paid Social customers.
4. **Win the second purchase.** 61% of buyers order once; repeat buyers are 39% of customers but 64% of revenue. The typical gap between first and second order is about 93 days.
5. **Protect high-value customers.** The top 10% of customers generate 42.5% of revenue, and 1,041 proven repeat customers (INR 6.05M lifetime revenue) have been inactive for 90+ days.
6. **Bundle natural complements.** Phone cases appear in 62% of smartphone orders (lift 20.7), and skincare items are strongly bought together.

## Data model

```mermaid
erDiagram
    customers ||--o{ orders : places
    orders ||--|{ order_items : contains
    products ||--o{ order_items : "sold as"
    order_items ||--o| returns : "may have"
    customers { int customer_id PK
        text signup_date
        text city
        text acquisition_channel }
    products { int product_id PK
        text product_name
        text category
        real price
        real unit_cost }
    orders { int order_id PK
        int customer_id FK
        text order_date
        text status
        text payment_method }
    order_items { int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        real unit_price }
    returns { int return_id PK
        int order_item_id FK
        text return_date
        text reason }
    marketing_spend { text month
        text channel
        real spend }
```

| Table | Rows | Description |
|---|---|---|
| customers | 6,000 | Sign-up date, city, acquisition channel |
| products | 60 | Six categories with price and unit cost |
| orders | 7,749 | Completed or cancelled, payment method |
| order_items | 13,443 | Line items with quantity and price charged |
| returns | 886 | Returned items with reason |
| marketing_spend | 120 | Monthly spend by channel (2024-01 to 2025-12) |

## The 18 queries

| # | Query | Level | SQL concepts |
|---|---|---|---|
| 01 | [Monthly revenue, orders and average order value](queries/01_monthly_revenue_orders_aov.sql) | Beginner | JOIN, GROUP BY, COUNT(DISTINCT), date functions |
| 02 | [Top 10 products by revenue, with gross margin](queries/02_top_products_revenue_margin.sql) | Beginner | multi-table JOIN, calculated columns, ORDER BY / LIMIT |
| 03 | [Category profitability after returns](queries/03_category_profitability_returns.sql) | Intermediate | CTE, LEFT JOIN, conditional aggregation with CASE |
| 04 | [Revenue by city and acquisition channel (pivot)](queries/04_revenue_city_by_channel_pivot.sql) | Intermediate | pivoting with CASE, multi-table JOIN, share of total with a window function |
| 05 | [Signed-up customers who never completed a purchase](queries/05_customers_never_purchased.sql) | Intermediate | anti-join (LEFT JOIN ... IS NULL), subquery, conditional aggregation |
| 06 | [Cancellation rate and cancelled value by payment method](queries/06_cancellations_by_payment_method.sql) | Intermediate | CTE, conditional aggregation, rates |
| 07 | [Month-over-month and year-over-year revenue growth](queries/07_mom_yoy_revenue_growth.sql) | Intermediate | CTE, LAG() window function |
| 08 | [Top 3 products in every category](queries/08_top3_products_per_category.sql) | Intermediate | ROW_NUMBER() OVER (PARTITION BY ...), filtering on a window result with a CTE |
| 09 | [Cumulative revenue and 3-month moving average](queries/09_running_total_moving_average.sql) | Intermediate | running SUM and moving AVG with window frames (ROWS BETWEEN) |
| 10 | [How long do customers wait between orders?](queries/10_days_between_orders.sql) | Intermediate | ROW_NUMBER(), LAG() with PARTITION BY, date arithmetic with julianday() |
| 11 | [Customer revenue concentration (Pareto analysis)](queries/11_customer_revenue_deciles_pareto.sql) | Advanced | NTILE(), window function over an aggregate, cumulative share |
| 12 | [Monthly cohort retention matrix](queries/12_monthly_cohort_retention.sql) | Advanced | multi-step CTEs, cohort definition, month arithmetic, retention percentages |
| 13 | [90-day repeat purchase rate by acquisition channel](queries/13_repeat_rate_by_channel_90d.sql) | Advanced | CTEs, self-join on orders, conditional MAX flag, observation-window control |
| 14 | [Purchase frequency distribution](queries/14_purchase_frequency_distribution.sql) | Intermediate | nested aggregation, CASE bucketing, share of total with a window function |
| 15 | [RFM customer segmentation](queries/15_rfm_segmentation.sql) | Advanced | Recency/Frequency/Monetary scoring, NTILE(), CASE segmentation, CTE chain |
| 16 | [Customer acquisition cost and return on marketing spend by channel](queries/16_cac_and_return_on_spend_by_channel.sql) | Advanced | joining three independent aggregates (CTEs), unit economics (CAC, profit per customer, return on spend) |
| 17 | [Products frequently bought together (market basket analysis)](queries/17_product_affinity_market_basket.sql) | Advanced | self-join on order_items, support / confidence / lift |
| 18 | [At-risk high-value customers (win-back list)](queries/18_at_risk_high_value_customers.sql) | Advanced | CTE, HAVING, date arithmetic, COUNT(*) OVER () to report the size of the whole list |

## Repository structure

```
sql-case-study-ecommerce-analytics/
  index.html                 portfolio page (host with GitHub Pages)
  README.md
  sql/schema.sql             table definitions
  data/shopkart.db           ready-to-query SQLite database
  data/csv/                  the same tables as CSV (for PostgreSQL, MySQL, BigQuery, Excel)
  queries/                   18 .sql files, each with business question and concepts in the header
  outputs/                   result of every query as CSV
  docs/insights.md           full write-up: question, SQL, output, insight, action
  scripts/                   generate_data.py, run_queries.py, build_report.py
```

## How to run it

Requires Python 3.8+ (no extra packages). SQLite 3.25+ is needed for window functions.

```bash
python scripts/generate_data.py     # builds data/shopkart.db and data/csv/*.csv
python scripts/run_queries.py       # runs all 18 queries, writes outputs/*.csv
python scripts/build_report.py      # rebuilds docs/insights.md and index.html
```

Or open `data/shopkart.db` in DB Browser for SQLite, DBeaver or VS Code and run any file from `queries/`.

**Using another database?** Import `data/csv/*.csv`. The SQL is standard apart from SQLite date helpers:
`strftime('%Y-%m', d)` becomes `TO_CHAR(d, 'YYYY-MM')` in PostgreSQL or `DATE_FORMAT(d, '%Y-%m')` in MySQL, and
`julianday(a) - julianday(b)` becomes `a - b` (PostgreSQL dates) or `DATEDIFF(a, b)` (MySQL).

## Skills demonstrated

Joins (inner, left, anti-join, self-join), aggregation and conditional aggregation, CTEs, window functions
(ROW_NUMBER, LAG, NTILE, running totals, moving averages), cohort retention, RFM segmentation, Pareto analysis,
unit economics (CAC, return on spend), market basket analysis (support, confidence, lift), and translating results into recommendations.

## Author

Ansh Tayade | anshtayade132@gmail.com
