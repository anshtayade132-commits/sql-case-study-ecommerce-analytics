# Insights report: ShopKart e-commerce analytics

Each section gives the business question, the SQL, a preview of the real output, the insight and a recommended action. All figures come from the synthetic ShopKart database (fictional company, INR).

## Key findings

1. **Fix the profit mix.** Electronics is 34% of revenue but about 9% of profit; Fashion earns 46% of profit but loses 7 margin points to returns (Queries 02, 03).
2. **Reduce COD cancellations.** COD cancels 5 times more often than UPI and drives 57% of all cancellations (Query 06).
3. **Reallocate marketing spend.** Influencer and Paid Social return less than they cost, while Referral and Organic return 4x to 10x (Queries 05, 13, 16).
4. **Win the second purchase.** 61% of buyers order once, repeat buyers produce 64% of revenue, and the natural gap is about 93 days (Queries 10, 12, 14, 15).
5. **Protect high-value customers.** The top 10% of customers generate 42.5% of revenue and 1,041 proven repeat customers are inactive (Queries 11, 18).
6. **Bundle natural complements.** Phone and skincare accessories show lifts of 6x to 21x (Query 17).

## Query 01: Monthly revenue, orders and average order value

**Level:** Beginner  |  **Concepts:** JOIN, GROUP BY, COUNT(DISTINCT), date functions

**Business question:** How is the business growing month by month, and is growth coming from more orders or bigger baskets?

SQL: [`queries/01_monthly_revenue_orders_aov.sql`](../queries/01_monthly_revenue_orders_aov.sql)  |  Full output: [`outputs/01_monthly_revenue_orders_aov.csv`](../outputs/01_monthly_revenue_orders_aov.csv)

| month | orders | revenue | avg_order_value |
|---|---|---|---|
| 2024-01 | 56 | 111,100 | 1,984 |
| 2024-02 | 83 | 184,510 | 2,223 |
| 2024-03 | 125 | 289,800 | 2,318 |
| 2024-04 | 164 | 414,543 | 2,528 |
| 2024-05 | 188 | 354,909 | 1,888 |
| 2024-06 | 236 | 504,965 | 2,140 |
| 2024-07 | 226 | 537,696 | 2,379 |
| 2024-08 | 229 | 473,977 | 2,070 |
| 2024-09 | 262 | 554,374 | 2,116 |
| 2024-10 | 350 | 710,108 | 2,029 |

*Showing 10 of 24 rows. Full result in the outputs folder.*

**Insight:** Revenue grew from INR 111K in Jan 2024 to INR 1.0M in Dec 2025, INR 15.5M in total over two years. Average order value stayed in a narrow INR 1,900 to 2,500 band, so growth is almost entirely volume-driven (orders rose from 56 to 491 a month).

**Recommended action:** Basket size is an untapped lever: test bundles and free-delivery thresholds to lift AOV.

## Query 02: Top 10 products by revenue, with gross margin

**Level:** Beginner  |  **Concepts:** multi-table JOIN, calculated columns, ORDER BY / LIMIT

**Business question:** Which products drive revenue, and are they also the ones that make money?

SQL: [`queries/02_top_products_revenue_margin.sql`](../queries/02_top_products_revenue_margin.sql)  |  Full output: [`outputs/02_top_products_revenue_margin.csv`](../outputs/02_top_products_revenue_margin.csv)

| product_name | category | units_sold | revenue | gross_profit | margin_pct |
|---|---|---|---|---|---|
| Smartphone 5G | Electronics | 176 | 3,031,932 | 155,117 | 5.1 |
| Running Shoes | Fashion | 326 | 928,041 | 368,325 | 39.7 |
| Dinner Set | Home | 254 | 675,539 | 149,205 | 22.1 |
| Kurta Set | Fashion | 372 | 637,116 | 250,519 | 39.3 |
| Smartwatch | Electronics | 176 | 581,534 | 42,377 | 7.3 |
| Cookware Set | Home | 234 | 557,652 | 159,903 | 28.7 |
| Backpack | Fashion | 359 | 543,980 | 201,264 | 37 |
| Slim Fit Jeans | Fashion | 352 | 499,317 | 184,048 | 36.9 |
| Hoodie | Fashion | 355 | 439,517 | 194,034 | 44.1 |
| Perfume | Beauty | 351 | 397,768 | 150,247 | 37.8 |

**Insight:** Smartphone 5G is the top product by revenue (INR 3.03M, about 20% of all revenue) but earns only a 5.1% margin, roughly INR 155K of gross profit. Running Shoes earns more profit (INR 368K) on less than a third of the revenue.

**Recommended action:** Judge products on profit, not revenue. Keep smartphones as a traffic driver but pair them with high-margin accessories (see Query 17).

## Query 03: Category profitability after returns

**Level:** Intermediate  |  **Concepts:** CTE, LEFT JOIN, conditional aggregation with CASE

**Business question:** Which categories look good on revenue but lose their profit once returns are counted?

SQL: [`queries/03_category_profitability_returns.sql`](../queries/03_category_profitability_returns.sql)  |  Full output: [`outputs/03_category_profitability_returns.csv`](../outputs/03_category_profitability_returns.csv)

| category | revenue | margin_pct | return_rate_pct | profit_after_returns | margin_after_returns_pct |
|---|---|---|---|---|---|
| Fashion | 4,404,884 | 40.6 | 17.6 | 1,482,365 | 33.7 |
| Beauty | 1,722,048 | 38.5 | 4 | 640,954 | 37.2 |
| Home | 2,547,996 | 25.8 | 5.4 | 618,994 | 24.3 |
| Electronics | 5,235,914 | 5.6 | 6.6 | 276,828 | 5.3 |
| Books | 542,669 | 20.8 | 1.3 | 111,160 | 20.5 |
| Grocery | 1,040,207 | 9.2 | 1.3 | 94,387 | 9.1 |

**Insight:** Electronics is the largest category (INR 5.24M, 34% of revenue) but yields only INR 277K of profit after returns, about 9% of the total. Fashion produces INR 1.48M, around 46% of profit, yet its 17.6% return rate cuts its margin from 40.6% to 33.7%.

**Recommended action:** Reduce Fashion returns (size guides, better product descriptions and photos): every point recovered goes almost straight to profit.

## Query 04: Revenue by city and acquisition channel (pivot)

**Level:** Intermediate  |  **Concepts:** pivoting with CASE, multi-table JOIN, share of total with a window function

**Business question:** Where does revenue come from geographically, and which channels matter in each city?

SQL: [`queries/04_revenue_city_by_channel_pivot.sql`](../queries/04_revenue_city_by_channel_pivot.sql)  |  Full output: [`outputs/04_revenue_city_by_channel_pivot.csv`](../outputs/04_revenue_city_by_channel_pivot.csv)

| city | organic_search | paid_search | paid_social | referral | influencer | total_revenue | share_of_total_pct |
|---|---|---|---|---|---|---|---|
| Mumbai | 1,110,019 | 580,224 | 502,984 | 632,487 | 224,748 | 3,050,462 | 19.7 |
| Delhi | 1,025,638 | 474,596 | 526,905 | 722,170 | 178,132 | 2,927,441 | 18.9 |
| Bengaluru | 754,117 | 457,016 | 327,485 | 529,894 | 195,308 | 2,263,820 | 14.6 |
| Hyderabad | 708,738 | 468,985 | 213,628 | 402,457 | 232,154 | 2,025,962 | 13.1 |
| Pune | 658,676 | 447,515 | 309,681 | 331,437 | 146,731 | 1,894,041 | 12.2 |
| Chennai | 371,814 | 220,092 | 185,026 | 337,022 | 114,105 | 1,228,059 | 7.9 |
| Ahmedabad | 416,631 | 246,708 | 168,976 | 283,377 | 92,457 | 1,208,149 | 7.8 |
| Kolkata | 293,958 | 142,412 | 125,847 | 253,143 | 80,425 | 895,785 | 5.8 |

**Insight:** Mumbai and Delhi generate 38.6% of revenue, and the top five cities (adding Bengaluru, Hyderabad and Pune) account for 78.5%. Organic Search is the largest channel in all eight cities. Kolkata is the smallest market at 5.8%.

**Recommended action:** Prioritise stock availability, delivery speed and local campaigns in the top five cities, and test whether Kolkata and Chennai are under-invested or simply smaller markets.

## Query 05: Signed-up customers who never completed a purchase

**Level:** Intermediate  |  **Concepts:** anti-join (LEFT JOIN ... IS NULL), subquery, conditional aggregation

**Business question:** Which acquisition channels bring in sign-ups that never convert?

SQL: [`queries/05_customers_never_purchased.sql`](../queries/05_customers_never_purchased.sql)  |  Full output: [`outputs/05_customers_never_purchased.csv`](../outputs/05_customers_never_purchased.csv)

| acquisition_channel | signups | never_purchased | never_purchased_pct |
|---|---|---|---|
| Influencer | 857 | 385 | 44.9 |
| Paid Social | 1,460 | 589 | 40.3 |
| Paid Search | 1,248 | 345 | 27.6 |
| Organic Search | 1,642 | 283 | 17.2 |
| Referral | 793 | 84 | 10.6 |

**Insight:** Influencer (44.9%) and Paid Social (40.3%) sign-ups most often never buy, versus 10.6% for Referral and 17.2% for Organic Search. About 974 of the 2,317 sign-ups from those two channels never completed a purchase.

**Recommended action:** Add a first-purchase incentive and onboarding flow for social-sourced sign-ups, and judge those channels on purchases rather than sign-ups.

## Query 06: Cancellation rate and cancelled value by payment method

**Level:** Intermediate  |  **Concepts:** CTE, conditional aggregation, rates

**Business question:** Is any payment method causing a disproportionate share of cancellations, and how much revenue is at stake?

SQL: [`queries/06_cancellations_by_payment_method.sql`](../queries/06_cancellations_by_payment_method.sql)  |  Full output: [`outputs/06_cancellations_by_payment_method.csv`](../outputs/06_cancellations_by_payment_method.csv)

| payment_method | orders | cancelled_orders | cancel_rate_pct | cancelled_value |
|---|---|---|---|---|
| COD | 1,655 | 266 | 16.1 | 595,978 |
| NetBanking | 374 | 18 | 4.8 | 61,486 |
| Card | 1,528 | 57 | 3.7 | 89,603 |
| Wallet | 653 | 23 | 3.5 | 36,481 |
| UPI | 3,539 | 105 | 3 | 203,097 |

**Insight:** Cash on delivery cancels at 16.1%, against 3.0% for UPI, about 5 times higher. COD is 21% of orders but 57% of cancellations and 60% of cancelled order value (INR 596K).

**Recommended action:** Nudge customers to prepaid methods (small prepaid discount), add OTP or phone confirmation for high-value COD orders. Halving the COD cancel rate would recover about 133 orders, roughly INR 298K, over the two years.

## Query 07: Month-over-month and year-over-year revenue growth

**Level:** Intermediate  |  **Concepts:** CTE, LAG() window function

**Business question:** Are we growing after removing seasonality? Compare each month with last month and with the same month last year.

SQL: [`queries/07_mom_yoy_revenue_growth.sql`](../queries/07_mom_yoy_revenue_growth.sql)  |  Full output: [`outputs/07_mom_yoy_revenue_growth.csv`](../outputs/07_mom_yoy_revenue_growth.csv)

| month | revenue | mom_growth_pct | yoy_growth_pct |
|---|---|---|---|
| 2024-01 | 111,100 | - | - |
| 2024-02 | 184,510 | 66.1 | - |
| 2024-03 | 289,800 | 57.1 | - |
| 2024-04 | 414,543 | 43 | - |
| 2024-05 | 354,909 | -14.4 | - |
| 2024-06 | 504,965 | 42.3 | - |
| 2024-07 | 537,696 | 6.5 | - |
| 2024-08 | 473,977 | -11.9 | - |
| 2024-09 | 554,374 | 17 | - |
| 2024-10 | 710,108 | 28.1 | - |

*Showing 10 of 24 rows. Full result in the outputs folder.*

**Insight:** Revenue rose 74% in 2025 versus 2024 (INR 9.85M vs INR 5.65M), but year-over-year growth is slowing as the base grows: 36% in Oct, 47% in Nov and 30% in Dec 2025. Early-2025 growth rates (for example +491% in Jan) are inflated by the tiny 2024 base, and month-over-month swings of -23% to +30% are mostly noise.

**Recommended action:** Report growth on a rolling basis and set expectations for 30% to 50% annual growth rather than the triple-digit rates of the launch phase.

## Query 08: Top 3 products in every category

**Level:** Intermediate  |  **Concepts:** ROW_NUMBER() OVER (PARTITION BY ...), filtering on a window result with a CTE

**Business question:** What are the hero products in each category that merchandising should protect and promote?

SQL: [`queries/08_top3_products_per_category.sql`](../queries/08_top3_products_per_category.sql)  |  Full output: [`outputs/08_top3_products_per_category.csv`](../outputs/08_top3_products_per_category.csv)

| category | rank_in_category | product_name | revenue | share_of_category_pct |
|---|---|---|---|---|
| Beauty | 1 | Perfume | 397,768 | 23.1 |
| Beauty | 2 | Face Serum | 244,654 | 14.2 |
| Beauty | 3 | Sunscreen SPF 50 | 202,746 | 11.8 |
| Books | 1 | Exam Prep Guide | 109,254 | 20.1 |
| Books | 2 | Cookbook | 64,845 | 11.9 |
| Books | 3 | Comics Pack | 62,723 | 11.6 |
| Electronics | 1 | Smartphone 5G | 3,031,932 | 57.9 |
| Electronics | 2 | Smartwatch | 581,534 | 11.1 |
| Electronics | 3 | Bluetooth Speaker | 397,469 | 7.6 |
| Fashion | 1 | Running Shoes | 928,041 | 21.1 |

*Showing 10 of 18 rows. Full result in the outputs folder.*

**Insight:** Hero products are concentrated: Smartphone 5G is 57.9% of Electronics revenue, and in Home the Dinner Set and Cookware Set make up 48.4% of the category.

**Recommended action:** Protect stock and pricing on hero products, and reduce single-product risk by promoting the second and third ranked items.

## Query 09: Cumulative revenue and 3-month moving average

**Level:** Intermediate  |  **Concepts:** running SUM and moving AVG with window frames (ROWS BETWEEN)

**Business question:** What is the underlying revenue trend once monthly noise and seasonality are smoothed out?

SQL: [`queries/09_running_total_moving_average.sql`](../queries/09_running_total_moving_average.sql)  |  Full output: [`outputs/09_running_total_moving_average.csv`](../outputs/09_running_total_moving_average.csv)

| month | revenue | cumulative_revenue | moving_avg_3m |
|---|---|---|---|
| 2024-01 | 111,100 | 111,100 | 111,100 |
| 2024-02 | 184,510 | 295,610 | 147,805 |
| 2024-03 | 289,800 | 585,410 | 195,137 |
| 2024-04 | 414,543 | 999,953 | 296,284 |
| 2024-05 | 354,909 | 1,354,862 | 353,084 |
| 2024-06 | 504,965 | 1,859,826 | 424,805 |
| 2024-07 | 537,696 | 2,397,522 | 465,856 |
| 2024-08 | 473,977 | 2,871,499 | 505,546 |
| 2024-09 | 554,374 | 3,425,873 | 522,016 |
| 2024-10 | 710,108 | 4,135,981 | 579,486 |

*Showing 10 of 24 rows. Full result in the outputs folder.*

**Insight:** The 3-month moving average reached INR 1.02M in Dec 2025, up 37% on a year earlier, and it exposes a post-festive dip in early 2025 (INR 723K in Jan down to INR 593K in Mar) before recovery.

**Recommended action:** Plan inventory and campaigns around the Q1 trough, for example with a February and March promotion calendar.

## Query 10: How long do customers wait between orders?

**Level:** Intermediate  |  **Concepts:** ROW_NUMBER(), LAG() with PARTITION BY, date arithmetic with julianday()

**Business question:** What is the natural repurchase cycle, so that win-back and reminder campaigns can be timed correctly?

SQL: [`queries/10_days_between_orders.sql`](../queries/10_days_between_orders.sql)  |  Full output: [`outputs/10_days_between_orders.csv`](../outputs/10_days_between_orders.csv)

| order_no | orders | avg_days_since_previous_order |
|---|---|---|
| 2 | 1,687 | 93.3 |
| 3 | 724 | 89.1 |
| 4 | 309 | 78.3 |
| 5 | 135 | 69.3 |
| 6 | 70 | 64 |

**Insight:** Customers wait about 93 days between their first and second order, and the gap shrinks to about 64 days by the sixth order, so loyalty speeds up repurchase.

**Recommended action:** Trigger reminders and offers at roughly day 60 to 75 after an order, before the typical 93-day gap closes.

## Query 11: Customer revenue concentration (Pareto analysis)

**Level:** Advanced  |  **Concepts:** NTILE(), window function over an aggregate, cumulative share

**Business question:** How dependent is revenue on the best customers? What share comes from the top 10% and top 20%?

SQL: [`queries/11_customer_revenue_deciles_pareto.sql`](../queries/11_customer_revenue_deciles_pareto.sql)  |  Full output: [`outputs/11_customer_revenue_deciles_pareto.csv`](../outputs/11_customer_revenue_deciles_pareto.csv)

| decile | customers | revenue | share_pct | cumulative_share_pct |
|---|---|---|---|---|
| 1 | 432 | 6,591,496 | 42.5 | 42.5 |
| 2 | 432 | 2,620,400 | 16.9 | 59.5 |
| 3 | 432 | 1,784,363 | 11.5 | 71 |
| 4 | 432 | 1,355,710 | 8.8 | 79.7 |
| 5 | 431 | 1,038,783 | 6.7 | 86.4 |
| 6 | 431 | 771,538 | 5 | 91.4 |
| 7 | 431 | 562,055 | 3.6 | 95 |
| 8 | 431 | 396,168 | 2.6 | 97.6 |
| 9 | 431 | 247,001 | 1.6 | 99.2 |
| 10 | 431 | 126,204 | 0.8 | 100 |

**Insight:** Revenue is concentrated: the top 10% of customers (432 people) generate 42.5% of revenue and the top 20% generate 59.5%, while the bottom half contributes only 13.6%.

**Recommended action:** Create a VIP or loyalty tier for the top decile and protect their service levels; losing a handful of these customers hurts far more than losing many low spenders.

## Query 12: Monthly cohort retention matrix

**Level:** Advanced  |  **Concepts:** multi-step CTEs, cohort definition, month arithmetic, retention percentages

**Business question:** Of the customers who made their first purchase in a given month, what share come back 1, 2, 3 and 6 months later?

SQL: [`queries/12_monthly_cohort_retention.sql`](../queries/12_monthly_cohort_retention.sql)  |  Full output: [`outputs/12_monthly_cohort_retention.csv`](../outputs/12_monthly_cohort_retention.csv)

| cohort_month | cohort_size | month_1_pct | month_2_pct | month_3_pct | month_6_pct |
|---|---|---|---|---|---|
| 2024-01 | 55 | 1.8 | 3.6 | 9.1 | 7.3 |
| 2024-02 | 77 | 5.2 | 10.4 | 10.4 | 3.9 |
| 2024-03 | 115 | 9.6 | 7 | 7 | 3.5 |
| 2024-04 | 134 | 7.5 | 7.5 | 6 | 3.7 |
| 2024-05 | 147 | 9.5 | 11.6 | 10.2 | 6.1 |
| 2024-06 | 184 | 13 | 3.8 | 7.1 | 4.3 |
| 2024-07 | 143 | 12.6 | 9.1 | 17.5 | 6.3 |
| 2024-08 | 155 | 3.2 | 12.3 | 11.6 | 0.6 |
| 2024-09 | 187 | 16 | 10.2 | 9.6 | 5.9 |
| 2024-10 | 185 | 9.7 | 11.4 | 5.4 | 4.3 |

*Showing 10 of 24 rows. Full result in the outputs folder.*

**Insight:** On average 10.7% of first-time buyers purchase again in the following month, and typically 4% to 9% are still active in month 6; retention decays slowly rather than collapsing, consistent with the roughly 93-day repurchase cycle. Cohorts from Jul to Oct 2025 look somewhat better (month 1 up to 16.6%), but cohorts of about 200 customers make single cells noisy.

**Recommended action:** Aim a second-purchase campaign at days 30 to 90 instead of waiting for customers to lapse, and keep tracking recent cohorts to confirm the improvement.

## Query 13: 90-day repeat purchase rate by acquisition channel

**Level:** Advanced  |  **Concepts:** CTEs, self-join on orders, conditional MAX flag, observation-window control

**Business question:** Which channels bring customers who actually come back, not just buy once?

SQL: [`queries/13_repeat_rate_by_channel_90d.sql`](../queries/13_repeat_rate_by_channel_90d.sql)  |  Full output: [`outputs/13_repeat_rate_by_channel_90d.csv`](../outputs/13_repeat_rate_by_channel_90d.csv)

| acquisition_channel | first_time_buyers | repeat_buyers_90d | repeat_rate_90d_pct |
|---|---|---|---|
| Referral | 598 | 246 | 41.1 |
| Organic Search | 1,136 | 344 | 30.3 |
| Paid Search | 767 | 175 | 22.8 |
| Influencer | 404 | 56 | 13.9 |
| Paid Social | 729 | 96 | 13.2 |

**Insight:** Referral customers are 3.1 times as likely to repeat within 90 days as Paid Social customers (41.1% vs 13.2%). Organic Search is 30.3%, Paid Search 22.8%, Influencer 13.9%.

**Recommended action:** Invest in the referral programme (better rewards, easier sharing) and treat Paid Social and Influencer customers as needing a dedicated retention journey.

## Query 14: Purchase frequency distribution

**Level:** Intermediate  |  **Concepts:** nested aggregation, CASE bucketing, share of total with a window function

**Business question:** What share of buyers purchase only once, and how much revenue do repeat buyers contribute?

SQL: [`queries/14_purchase_frequency_distribution.sql`](../queries/14_purchase_frequency_distribution.sql)  |  Full output: [`outputs/14_purchase_frequency_distribution.csv`](../outputs/14_purchase_frequency_distribution.csv)

| frequency_bucket | customers | pct_of_customers | revenue | pct_of_revenue |
|---|---|---|---|---|
| 1 order | 2,627 | 60.9 | 5,581,814 | 36 |
| 2 orders | 963 | 22.3 | 4,229,274 | 27.3 |
| 3 orders | 415 | 9.6 | 2,576,845 | 16.6 |
| 4 orders | 174 | 4 | 1,532,883 | 9.9 |
| 5+ orders | 135 | 3.1 | 1,572,901 | 10.2 |

**Insight:** 60.9% of buyers have ordered only once and generate 36.0% of revenue. Repeat buyers (2+ orders) are 39.1% of customers but 64.0% of revenue, and the 3.1% with 5+ orders deliver 10.2% of revenue.

**Recommended action:** The cheapest growth lever is converting one-time buyers into repeat buyers; set a target such as lifting the repeat share from 39% to 45%.

## Query 15: RFM customer segmentation

**Level:** Advanced  |  **Concepts:** Recency/Frequency/Monetary scoring, NTILE(), CASE segmentation, CTE chain

**Business question:** Which customer segments should get VIP treatment, win-back offers or a second-order nudge?

SQL: [`queries/15_rfm_segmentation.sql`](../queries/15_rfm_segmentation.sql)  |  Full output: [`outputs/15_rfm_segmentation.csv`](../outputs/15_rfm_segmentation.csv)

| segment | customers | pct_of_customers | revenue | pct_of_revenue | avg_spend | avg_days_since_last_order |
|---|---|---|---|---|---|---|
| 1 Champions | 497 | 11.5 | 3,845,507 | 24.8 | 7,737 | 75 |
| 2 At-risk loyal | 227 | 5.3 | 1,837,123 | 11.9 | 8,093 | 356 |
| 3 Potential loyalists | 533 | 12.4 | 2,330,273 | 15 | 4,372 | 88 |
| 4 Recent one-time buyers | 1,126 | 26.1 | 2,389,618 | 15.4 | 2,122 | 95 |
| 5 Lapsed / low engagement | 1,931 | 44.8 | 5,091,197 | 32.9 | 2,637 | 427 |

**Insight:** Champions are 11.5% of customers and 24.8% of revenue. 'At-risk loyal' customers (227 people, average spend INR 8,093, the highest of any segment) have been inactive for about a year. 1,126 recent one-time buyers have not yet placed a second order, and 44.8% of customers are lapsed or low engagement.

**Recommended action:** VIP treatment for Champions, win-back offers for At-risk loyal, and an automated second-order nudge for Recent one-time buyers.

## Query 16: Customer acquisition cost and return on marketing spend by channel

**Level:** Advanced  |  **Concepts:** joining three independent aggregates (CTEs), unit economics (CAC, profit per customer, return on spend)

**Business question:** Which channels are worth the money? Compare CAC with the gross profit each channel's customers have produced.

SQL: [`queries/16_cac_and_return_on_spend_by_channel.sql`](../queries/16_cac_and_return_on_spend_by_channel.sql)  |  Full output: [`outputs/16_cac_and_return_on_spend_by_channel.csv`](../outputs/16_cac_and_return_on_spend_by_channel.csv)

| channel | customers | marketing_spend | cac | revenue_per_customer | gross_profit_per_customer | gross_profit_per_rupee_spent |
|---|---|---|---|---|---|---|
| Organic Search | 1,642 | 122,533 | 75 | 3,252 | 748 | 10.02 |
| Referral | 793 | 210,695 | 266 | 4,404 | 1,064 | 4.01 |
| Paid Search | 1,248 | 542,649 | 435 | 2,434 | 550 | 1.26 |
| Paid Social | 1,460 | 703,157 | 482 | 1,617 | 382 | 0.79 |
| Influencer | 857 | 598,577 | 698 | 1,475 | 344 | 0.49 |

**Insight:** Organic Search returns INR 10.02 of gross profit per rupee spent and Referral INR 4.01. Paid Search is marginal at 1.26. Paid Social (0.79) and Influencer (0.49) return less than they cost: together they absorbed INR 1.30M of spend and produced about INR 0.85M of gross profit, a shortfall of roughly INR 0.45M before any other costs.

**Recommended action:** Cap Influencer and Paid Social budgets, reinvest in Referral and Paid Search tests, and re-check in six months because the newest customers have not yet matured.

## Query 17: Products frequently bought together (market basket analysis)

**Level:** Advanced  |  **Concepts:** self-join on order_items, support / confidence / lift

**Business question:** Which product pairs should be bundled, cross-sold on the product page or placed together in recommendations?

SQL: [`queries/17_product_affinity_market_basket.sql`](../queries/17_product_affinity_market_basket.sql)  |  Full output: [`outputs/17_product_affinity_market_basket.csv`](../outputs/17_product_affinity_market_basket.csv)

| product_a | product_b | orders_together | pct_of_a_orders_with_b | lift |
|---|---|---|---|---|
| Moisturiser | Sunscreen SPF 50 | 133 | 34 | 6.4 |
| Face Wash | Moisturiser | 115 | 39.5 | 7.4 |
| Shampoo | Conditioner | 108 | 47.8 | 10.7 |
| Smartphone 5G | Phone Case | 93 | 62.4 | 20.7 |
| Running Shoes | Sports Socks (3 pack) | 90 | 35.4 | 6.8 |
| Slim Fit Jeans | Leather Belt | 72 | 26.6 | 5.5 |
| Smartphone 5G | Screen Guard | 66 | 44.3 | 16.5 |
| Face Wash | Sunscreen SPF 50 | 52 | 17.9 | 3.4 |
| Phone Case | Screen Guard | 46 | 20.9 | 7.8 |
| Tea 500g | Instant Coffee | 41 | 20.5 | 5.7 |

**Insight:** Strong complements exist: 62.4% of Smartphone 5G orders also include a Phone Case (lift 20.7), 47.8% of Shampoo orders include Conditioner (lift 10.7), and Moisturiser appears with both Face Wash and Sunscreen. A lift above 1 means the pair is bought together more often than chance would predict.

**Recommended action:** Launch bundles: a phone accessory bundle and a skincare routine bundle (Face Wash, Moisturiser, Sunscreen), and show them as 'frequently bought together' on product pages.

## Query 18: At-risk high-value customers (win-back list)

**Level:** Advanced  |  **Concepts:** CTE, HAVING, date arithmetic, COUNT(*) OVER () to report the size of the whole list

**Business question:** Which proven repeat customers have gone quiet for 90+ days and should be contacted first?

SQL: [`queries/18_at_risk_high_value_customers.sql`](../queries/18_at_risk_high_value_customers.sql)  |  Full output: [`outputs/18_at_risk_high_value_customers.csv`](../outputs/18_at_risk_high_value_customers.csv)

| customer_id | city | acquisition_channel | orders | lifetime_revenue | last_order_date | days_since_last_order | total_customers_on_list |
|---|---|---|---|---|---|---|---|
| 1824 | Pune | Organic Search | 4 | 60,241 | 2024-09-06 | 481 | 1,041 |
| 5710 | Hyderabad | Organic Search | 2 | 58,402 | 2025-04-11 | 264 | 1,041 |
| 3942 | Hyderabad | Influencer | 2 | 56,053 | 2024-07-29 | 520 | 1,041 |
| 4139 | Hyderabad | Paid Search | 2 | 54,141 | 2025-07-26 | 158 | 1,041 |
| 721 | Delhi | Organic Search | 8 | 47,628 | 2024-12-10 | 386 | 1,041 |
| 4884 | Delhi | Paid Social | 2 | 46,731 | 2025-02-26 | 308 | 1,041 |
| 2898 | Mumbai | Organic Search | 4 | 44,471 | 2024-11-13 | 413 | 1,041 |
| 2564 | Pune | Referral | 4 | 43,556 | 2024-07-05 | 544 | 1,041 |
| 4501 | Mumbai | Organic Search | 4 | 41,346 | 2024-11-28 | 398 | 1,041 |
| 2028 | Hyderabad | Paid Search | 2 | 40,094 | 2025-01-19 | 346 | 1,041 |

*Showing 10 of 20 rows. Full result in the outputs folder.*

**Insight:** 1,041 repeat customers (2+ orders) have been silent for more than 90 days. Together they have spent INR 6.05M, 39% of all revenue, and the top 20 alone are worth INR 795K. 15 of the top 20 came through Organic Search or Referral.

**Recommended action:** Run personal win-back outreach to the top 20 to 50 by value (offer plus category recommendation) and track the reactivation rate.
