"""Build docs/insights.md and index.html from queries/*.sql and outputs/*.csv.

Run after run_queries.py:  python scripts/build_report.py
The insight text below was written after reading the actual query results.
"""
import csv
import glob
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# insight and recommended action per query number
INSIGHTS = {
    "01": ("Revenue grew from INR 111K in Jan 2024 to INR 1.0M in Dec 2025, INR 15.5M in total over two years. "
           "Average order value stayed in a narrow INR 1,900 to 2,500 band, so growth is almost entirely volume-driven "
           "(orders rose from 56 to 491 a month).",
           "Basket size is an untapped lever: test bundles and free-delivery thresholds to lift AOV."),
    "02": ("Smartphone 5G is the top product by revenue (INR 3.03M, about 20% of all revenue) but earns only a 5.1% margin, "
           "roughly INR 155K of gross profit. Running Shoes earns more profit (INR 368K) on less than a third of the revenue.",
           "Judge products on profit, not revenue. Keep smartphones as a traffic driver but pair them with high-margin accessories (see Query 17)."),
    "03": ("Electronics is the largest category (INR 5.24M, 34% of revenue) but yields only INR 277K of profit after returns, about 9% of the total. "
           "Fashion produces INR 1.48M, around 46% of profit, yet its 17.6% return rate cuts its margin from 40.6% to 33.7%.",
           "Reduce Fashion returns (size guides, better product descriptions and photos): every point recovered goes almost straight to profit."),
    "04": ("Mumbai and Delhi generate 38.6% of revenue, and the top five cities (adding Bengaluru, Hyderabad and Pune) account for 78.5%. "
           "Organic Search is the largest channel in all eight cities. Kolkata is the smallest market at 5.8%.",
           "Prioritise stock availability, delivery speed and local campaigns in the top five cities, and test whether Kolkata and Chennai are under-invested or simply smaller markets."),
    "05": ("Influencer (44.9%) and Paid Social (40.3%) sign-ups most often never buy, versus 10.6% for Referral and 17.2% for Organic Search. "
           "About 974 of the 2,317 sign-ups from those two channels never completed a purchase.",
           "Add a first-purchase incentive and onboarding flow for social-sourced sign-ups, and judge those channels on purchases rather than sign-ups."),
    "06": ("Cash on delivery cancels at 16.1%, against 3.0% for UPI, about 5 times higher. COD is 21% of orders but 57% of cancellations and 60% of cancelled order value (INR 596K).",
           "Nudge customers to prepaid methods (small prepaid discount), add OTP or phone confirmation for high-value COD orders. Halving the COD cancel rate would recover about 133 orders, roughly INR 298K, over the two years."),
    "07": ("Revenue rose 74% in 2025 versus 2024 (INR 9.85M vs INR 5.65M), but year-over-year growth is slowing as the base grows: 36% in Oct, 47% in Nov and 30% in Dec 2025. "
           "Early-2025 growth rates (for example +491% in Jan) are inflated by the tiny 2024 base, and month-over-month swings of -23% to +30% are mostly noise.",
           "Report growth on a rolling basis and set expectations for 30% to 50% annual growth rather than the triple-digit rates of the launch phase."),
    "08": ("Hero products are concentrated: Smartphone 5G is 57.9% of Electronics revenue, and in Home the Dinner Set and Cookware Set make up 48.4% of the category.",
           "Protect stock and pricing on hero products, and reduce single-product risk by promoting the second and third ranked items."),
    "09": ("The 3-month moving average reached INR 1.02M in Dec 2025, up 37% on a year earlier, and it exposes a post-festive dip in early 2025 (INR 723K in Jan down to INR 593K in Mar) before recovery.",
           "Plan inventory and campaigns around the Q1 trough, for example with a February and March promotion calendar."),
    "10": ("Customers wait about 93 days between their first and second order, and the gap shrinks to about 64 days by the sixth order, so loyalty speeds up repurchase.",
           "Trigger reminders and offers at roughly day 60 to 75 after an order, before the typical 93-day gap closes."),
    "11": ("Revenue is concentrated: the top 10% of customers (432 people) generate 42.5% of revenue and the top 20% generate 59.5%, while the bottom half contributes only 13.6%.",
           "Create a VIP or loyalty tier for the top decile and protect their service levels; losing a handful of these customers hurts far more than losing many low spenders."),
    "12": ("On average 10.7% of first-time buyers purchase again in the following month, and typically 4% to 9% are still active in month 6; retention decays slowly rather than collapsing, consistent with the roughly 93-day repurchase cycle. "
           "Cohorts from Jul to Oct 2025 look somewhat better (month 1 up to 16.6%), but cohorts of about 200 customers make single cells noisy.",
           "Aim a second-purchase campaign at days 30 to 90 instead of waiting for customers to lapse, and keep tracking recent cohorts to confirm the improvement."),
    "13": ("Referral customers are 3.1 times as likely to repeat within 90 days as Paid Social customers (41.1% vs 13.2%). Organic Search is 30.3%, Paid Search 22.8%, Influencer 13.9%.",
           "Invest in the referral programme (better rewards, easier sharing) and treat Paid Social and Influencer customers as needing a dedicated retention journey."),
    "14": ("60.9% of buyers have ordered only once and generate 36.0% of revenue. Repeat buyers (2+ orders) are 39.1% of customers but 64.0% of revenue, and the 3.1% with 5+ orders deliver 10.2% of revenue.",
           "The cheapest growth lever is converting one-time buyers into repeat buyers; set a target such as lifting the repeat share from 39% to 45%."),
    "15": ("Champions are 11.5% of customers and 24.8% of revenue. 'At-risk loyal' customers (227 people, average spend INR 8,093, the highest of any segment) have been inactive for about a year. "
           "1,126 recent one-time buyers have not yet placed a second order, and 44.8% of customers are lapsed or low engagement.",
           "VIP treatment for Champions, win-back offers for At-risk loyal, and an automated second-order nudge for Recent one-time buyers."),
    "16": ("Organic Search returns INR 10.02 of gross profit per rupee spent and Referral INR 4.01. Paid Search is marginal at 1.26. Paid Social (0.79) and Influencer (0.49) return less than they cost: "
           "together they absorbed INR 1.30M of spend and produced about INR 0.85M of gross profit, a shortfall of roughly INR 0.45M before any other costs.",
           "Cap Influencer and Paid Social budgets, reinvest in Referral and Paid Search tests, and re-check in six months because the newest customers have not yet matured."),
    "17": ("Strong complements exist: 62.4% of Smartphone 5G orders also include a Phone Case (lift 20.7), 47.8% of Shampoo orders include Conditioner (lift 10.7), and Moisturiser appears with both Face Wash and Sunscreen. "
           "A lift above 1 means the pair is bought together more often than chance would predict.",
           "Launch bundles: a phone accessory bundle and a skincare routine bundle (Face Wash, Moisturiser, Sunscreen), and show them as 'frequently bought together' on product pages."),
    "18": ("1,041 repeat customers (2+ orders) have been silent for more than 90 days. Together they have spent INR 6.05M, 39% of all revenue, and the top 20 alone are worth INR 795K. "
           "15 of the top 20 came through Organic Search or Referral.",
           "Run personal win-back outreach to the top 20 to 50 by value (offer plus category recommendation) and track the reactivation rate."),
}

SUMMARY = [
    ("Fix the profit mix", "Electronics is 34% of revenue but about 9% of profit; Fashion earns 46% of profit but loses 7 margin points to returns (Queries 02, 03)."),
    ("Reduce COD cancellations", "COD cancels 5 times more often than UPI and drives 57% of all cancellations (Query 06)."),
    ("Reallocate marketing spend", "Influencer and Paid Social return less than they cost, while Referral and Organic return 4x to 10x (Queries 05, 13, 16)."),
    ("Win the second purchase", "61% of buyers order once, repeat buyers produce 64% of revenue, and the natural gap is about 93 days (Queries 10, 12, 14, 15)."),
    ("Protect high-value customers", "The top 10% of customers generate 42.5% of revenue and 1,041 proven repeat customers are inactive (Queries 11, 18)."),
    ("Bundle natural complements", "Phone and skincare accessories show lifts of 6x to 21x (Query 17)."),
]


def read_query(path):
    sql = open(path).read()
    meta = {}
    for line in sql.splitlines():
        if line.startswith("-- Query"):
            meta["title"] = line.split(":", 1)[1].strip()
        elif line.startswith("-- Level:"):
            meta["level"] = line.split(":", 1)[1].strip()
        elif line.startswith("-- Business question:"):
            meta["question"] = line.split(":", 1)[1].strip()
        elif line.startswith("-- Concepts:"):
            meta["concepts"] = line.split(":", 1)[1].strip()
    meta["sql"] = sql
    meta["name"] = os.path.splitext(os.path.basename(path))[0]
    meta["num"] = meta["name"][:2]
    return meta


def read_csv(name):
    with open(os.path.join(ROOT, "outputs", f"{name}.csv")) as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def fmt(col, v):
    if v == "":
        return "-"
    if col.endswith("_id") or col in ("decile", "order_no", "rank_in_category", "month", "cohort_month"):
        return v
    try:
        f = float(v)
    except ValueError:
        return v
    if f == int(f) and abs(f) >= 1000:
        return f"{int(f):,}"
    if f == int(f):
        return str(int(f))
    return v


def md_table(cols, rows, limit=None):
    shown = rows if limit is None else rows[:limit]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in shown:
        out.append("| " + " | ".join(fmt(c, v) for c, v in zip(cols, r)) + " |")
    if limit is not None and len(rows) > limit:
        out.append(f"\n*Showing {limit} of {len(rows)} rows. Full result in the outputs folder.*")
    return "\n".join(out)


def main():
    queries = [read_query(p) for p in sorted(glob.glob(os.path.join(ROOT, "queries", "*.sql")))]

    # ------------------------------------------------ markdown report
    md = ["# Insights report: ShopKart e-commerce analytics", "",
          "Each section gives the business question, the SQL, a preview of the real output, the insight and a recommended action. "
          "All figures come from the synthetic ShopKart database (fictional company, INR).", "",
          "## Key findings", ""]
    for i, (h, t) in enumerate(SUMMARY, 1):
        md.append(f"{i}. **{h}.** {t}")
    md.append("")
    for q in queries:
        cols, rows = read_csv(q["name"])
        ins, act = INSIGHTS[q["num"]]
        md += [f"## Query {q['num']}: {q['title']}", "",
               f"**Level:** {q['level']}  |  **Concepts:** {q['concepts']}", "",
               f"**Business question:** {q['question']}", "",
               f"SQL: [`queries/{q['name']}.sql`](../queries/{q['name']}.sql)  |  Full output: [`outputs/{q['name']}.csv`](../outputs/{q['name']}.csv)", "",
               md_table(cols, rows, limit=10), "",
               f"**Insight:** {ins}", "", f"**Recommended action:** {act}", ""]
    with open(os.path.join(ROOT, "docs", "insights.md"), "w") as f:
        f.write("\n".join(md))

    # ------------------------------------------------ html page
    e = html.escape
    parts = []
    nav = []
    for q in queries:
        cols, rows = read_csv(q["name"])
        ins, act = INSIGHTS[q["num"]]
        nav.append(f'<li><a href="#q{q["num"]}">{q["num"]}. {e(q["title"])}</a></li>')
        thead = "".join(f"<th>{e(c)}</th>" for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{e(fmt(c, v))}</td>" for c, v in zip(cols, r)) + "</tr>" for r in rows)
        lvl = q["level"].lower()
        parts.append(f"""
<section id="q{q['num']}" class="card">
  <div class="qhead"><h3>Query {q['num']}: {e(q['title'])}</h3><span class="badge {lvl}">{e(q['level'])}</span></div>
  <p class="question"><strong>Business question.</strong> {e(q['question'])}</p>
  <p class="concepts">SQL concepts: {e(q['concepts'])}</p>
  <details><summary>Show SQL</summary><pre><code>{e(q['sql'])}</code></pre></details>
  <div class="tablewrap"><table><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table></div>
  <p class="insight"><strong>Insight.</strong> {e(ins)}</p>
  <p class="action"><strong>Recommended action.</strong> {e(act)}</p>
</section>""")

    summary_html = "".join(f"<li><strong>{e(h)}.</strong> {e(t)}</li>" for h, t in SUMMARY)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SQL Case Study: E-commerce Analytics (ShopKart)</title>
<meta name="description" content="18 SQL queries on a synthetic e-commerce database: joins, window functions, cohort retention, RFM, CAC and market basket analysis, each with a business insight.">
<style>
:root {{ --bg:#ffffff; --fg:#1f2937; --muted:#6b7280; --card:#f8fafc; --border:#e2e8f0; --accent:#1f3a5f; --accent-soft:#e8eef7; --good:#166534; --code:#f1f5f9; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0f172a; --fg:#e5e7eb; --muted:#9ca3af; --card:#111c33; --border:#243049; --accent:#93b4e6; --accent-soft:#1b2a47; --good:#86efac; --code:#0b1325; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; background:var(--bg); color:var(--fg); line-height:1.55; }}
.wrap {{ max-width:980px; margin:0 auto; padding:32px 20px 64px; }}
h1 {{ color:var(--accent); font-size:2rem; margin:0 0 6px; }}
h2 {{ color:var(--accent); margin-top:40px; }}
h3 {{ margin:0; font-size:1.1rem; color:var(--accent); }}
.lead {{ color:var(--muted); font-size:1.05rem; margin-top:0; }}
.stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:12px; margin:24px 0; }}
.stat {{ background:var(--accent-soft); border-radius:10px; padding:14px; }}
.stat b {{ display:block; font-size:1.5rem; color:var(--accent); }}
.stat span {{ color:var(--muted); font-size:.85rem; }}
.card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:18px 20px; margin:20px 0; }}
.qhead {{ display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; }}
.badge {{ font-size:.75rem; padding:3px 10px; border-radius:999px; background:var(--accent-soft); color:var(--accent); }}
.concepts {{ color:var(--muted); font-size:.88rem; margin:4px 0 10px; }}
.insight {{ margin-bottom:4px; }}
.action {{ color:var(--good); margin-top:4px; }}
details {{ margin:8px 0 14px; }}
summary {{ cursor:pointer; color:var(--accent); font-weight:600; }}
pre {{ background:var(--code); padding:14px; border-radius:8px; overflow-x:auto; font-size:.82rem; }}
.tablewrap {{ overflow-x:auto; max-height:380px; overflow-y:auto; border:1px solid var(--border); border-radius:8px; }}
table {{ border-collapse:collapse; width:100%; font-size:.85rem; }}
th, td {{ padding:6px 10px; text-align:left; border-bottom:1px solid var(--border); white-space:nowrap; }}
th {{ position:sticky; top:0; background:var(--accent-soft); color:var(--accent); }}
ol.nav {{ columns:2; column-gap:30px; padding-left:20px; }}
ol.nav li {{ margin:3px 0; }}
a {{ color:var(--accent); }}
.pill-list li {{ margin:6px 0; }}
footer {{ margin-top:48px; color:var(--muted); font-size:.85rem; }}
@media (max-width:640px) {{ ol.nav {{ columns:1; }} h1 {{ font-size:1.6rem; }} }}
</style>
</head>
<body>
<div class="wrap">
<h1>SQL Case Study: E-commerce Analytics</h1>
<p class="lead">18 business questions answered in SQL on a synthetic e-commerce database (ShopKart, a fictional Indian online retailer). Every query comes with the business question, the SQL, the real output, an insight and a recommended action.</p>
<div class="stats">
<div class="stat"><b>18</b><span>queries</span></div>
<div class="stat"><b>6</b><span>related tables</span></div>
<div class="stat"><b>7,749</b><span>orders</span></div>
<div class="stat"><b>6,000</b><span>customers</span></div>
<div class="stat"><b>INR 15.5M</b><span>revenue analysed</span></div>
</div>
<p><strong>Tools:</strong> SQL (SQLite dialect), Python for data generation and automation. <strong>Skills shown:</strong> joins, CTEs, window functions, cohort retention, RFM segmentation, unit economics, market basket analysis.</p>
<p><a href="https://github.com/anshtayade132-commits/sql-case-study-ecommerce-analytics">View the code on GitHub</a>.</p>
<h2>Key findings</h2>
<ol class="pill-list">{summary_html}</ol>
<h2>All queries</h2>
<ol class="nav">{"".join(nav)}</ol>
<h2>Analysis</h2>
{"".join(parts)}
<footer>Fictional company and synthetic data generated with a fixed random seed, so every result is reproducible. Built by Ansh Tayade.</footer>
</div>
</body>
</html>"""
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(page)
    print("built docs/insights.md and index.html")


main()
