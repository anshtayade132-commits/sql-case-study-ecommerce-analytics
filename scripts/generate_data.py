"""Generate the synthetic ShopKart e-commerce database.

Run from the repo root:  python scripts/generate_data.py
Creates data/shopkart.db and CSV copies in data/csv/. The random seed is fixed,
so everyone gets exactly the same data and the same query results.

All data is synthetic. Behaviour (channel quality, COD cancellations, festive
seasonality, product bundles) is deliberately built in so the queries have
real patterns to discover.
"""
import csv
import math
import os
import random
import sqlite3
from datetime import date, timedelta

random.seed(42)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "shopkart.db")
CSV_DIR = os.path.join(ROOT, "data", "csv")
os.makedirs(CSV_DIR, exist_ok=True)

START = date(2024, 1, 1)
END = date(2025, 12, 31)
LAST_SIGNUP = date(2025, 12, 31)

# ---------------------------------------------------------------- products
CATALOG = {
    "Fashion": (0.45, [("Cotton T-Shirt", 499), ("Slim Fit Jeans", 1499), ("Running Shoes", 2999),
                       ("Kurta Set", 1799), ("Leather Belt", 699), ("Hoodie", 1299),
                       ("Formal Shirt", 1199), ("Sports Socks (3 pack)", 349),
                       ("Sunglasses", 999), ("Backpack", 1599)]),
    "Electronics": (0.12, [("Smartphone 5G", 17999), ("Wireless Earbuds", 1999), ("Phone Case", 299),
                           ("Screen Guard", 199), ("Power Bank 10000mAh", 1299), ("Smartwatch", 3499),
                           ("Bluetooth Speaker", 2199), ("USB-C Cable", 349),
                           ("Laptop Sleeve", 799), ("Webcam HD", 1899)]),
    "Home": (0.30, [("Bedsheet Set", 1199), ("Cookware Set", 2499), ("LED Table Lamp", 899),
                    ("Storage Boxes (set of 3)", 749), ("Wall Clock", 599), ("Curtains Pair", 1099),
                    ("Water Bottle 1L", 399), ("Dinner Set", 2799), ("Cushion Covers (5)", 549),
                    ("Door Mat", 299)]),
    "Beauty": (0.40, [("Face Wash", 249), ("Moisturiser", 399), ("Sunscreen SPF 50", 449),
                      ("Shampoo", 329), ("Conditioner", 349), ("Lipstick", 599),
                      ("Hair Oil", 279), ("Perfume", 1199), ("Face Serum", 799), ("Body Lotion", 359)]),
    "Grocery": (0.15, [("Basmati Rice 5kg", 649), ("Cold Pressed Oil 1L", 299), ("Tea 500g", 249),
                       ("Almonds 500g", 549), ("Instant Coffee", 399), ("Masala Combo", 349),
                       ("Oats 1kg", 189), ("Honey 500g", 329), ("Dry Fruit Mix", 699), ("Pasta 1kg", 159)]),
    "Books": (0.25, [("Fiction Bestseller", 349), ("Self-Help Book", 399), ("Kids Story Set", 599),
                     ("Cookbook", 499), ("Exam Prep Guide", 699), ("Business Biography", 449),
                     ("Comics Pack", 549), ("Notebook Pack", 299), ("Planner 2025", 349), ("Atlas", 399)]),
}
CAT_WEIGHT = {"Fashion": 24, "Electronics": 12, "Home": 16, "Beauty": 22, "Grocery": 18, "Books": 8}

products = []
pid = 1
for cat, (margin, items) in CATALOG.items():
    for name, price in items:
        m = margin + random.uniform(-0.05, 0.05)
        products.append((pid, name, cat, float(price), round(price * (1 - m), 2)))
        pid += 1
by_name = {p[1]: p for p in products}
by_cat = {}
for p in products:
    by_cat.setdefault(p[2], []).append(p)

BUNDLES = [("Smartphone 5G", "Phone Case", 0.55), ("Smartphone 5G", "Screen Guard", 0.50),
           ("Wireless Earbuds", "USB-C Cable", 0.20), ("Shampoo", "Conditioner", 0.45),
           ("Face Wash", "Moisturiser", 0.35), ("Moisturiser", "Sunscreen SPF 50", 0.30),
           ("Slim Fit Jeans", "Leather Belt", 0.25), ("Running Shoes", "Sports Socks (3 pack)", 0.35),
           ("Tea 500g", "Instant Coffee", 0.20), ("Smartwatch", "Power Bank 10000mAh", 0.15)]

# --------------------------------------------------------------- customers
CITIES = [("Mumbai", 20), ("Delhi", 19), ("Bengaluru", 17), ("Hyderabad", 11), ("Pune", 10),
          ("Chennai", 8), ("Kolkata", 7), ("Ahmedabad", 8)]
CHANNELS = {
    # share, P(first order), monthly order rate, mean lifetime in months, CAC (INR)
    "Organic Search": dict(share=0.27, p_first=0.86, rate=0.22, life=10, cac=60),
    "Paid Search": dict(share=0.20, p_first=0.78, rate=0.16, life=8, cac=390),
    "Paid Social": dict(share=0.25, p_first=0.62, rate=0.10, life=4, cac=430),
    "Referral": dict(share=0.13, p_first=0.92, rate=0.30, life=14, cac=170),
    "Influencer": dict(share=0.15, p_first=0.58, rate=0.09, life=3.5, cac=640),
}
N_CUSTOMERS = 6000
span = (LAST_SIGNUP - START).days


def weighted(pairs):
    items, weights = zip(*pairs)
    return random.choices(items, weights=weights)[0]


customers = []
for cid in range(1, N_CUSTOMERS + 1):
    # signups grow over time: sqrt-skewed towards later dates
    d = START + timedelta(days=int(span * (random.random() ** 0.8)))
    ch = random.choices(list(CHANNELS), weights=[c["share"] for c in CHANNELS.values()])[0]
    customers.append((cid, d.isoformat(), weighted(CITIES), ch))

# ------------------------------------------------------------------ orders
PAY = [("UPI", 45), ("COD", 22), ("Card", 20), ("Wallet", 8), ("NetBanking", 5)]
CANCEL_P = {"UPI": 0.03, "COD": 0.15, "Card": 0.04, "Wallet": 0.05, "NetBanking": 0.04}
RETURN_P = {"Fashion": 0.18, "Electronics": 0.07, "Home": 0.06, "Beauty": 0.04, "Grocery": 0.015, "Books": 0.01}
RETURN_REASONS = {"Fashion": ["Size issue", "Not as described", "Quality"],
                  "Electronics": ["Defective", "Not as described", "Changed mind"],
                  "Home": ["Damaged in transit", "Not as described", "Changed mind"],
                  "Beauty": ["Allergic reaction", "Not as described", "Changed mind"],
                  "Grocery": ["Damaged in transit", "Expired"],
                  "Books": ["Damaged in transit", "Wrong item"]}


def season_mult(d):
    # festive season (Oct-Nov) and year-end sale (Dec) lift demand; Feb-Mar is slow
    return {10: 1.5, 11: 1.45, 12: 1.2, 1: 0.95, 2: 0.8, 3: 0.85}.get(d.month, 1.0)


def exp_sample(mean):
    return -mean * math.log(1 - random.random())


order_rows, item_rows, return_rows = [], [], []
oid = iid = rid = 0


def make_order(cid, d):
    global oid, iid, rid
    oid += 1
    pay = weighted(PAY)
    status = "cancelled" if random.random() < CANCEL_P[pay] else "completed"
    order_rows.append((oid, cid, d.isoformat(), status, pay))
    n_lines = random.choices([1, 2, 3, 4], weights=[55, 28, 12, 5])[0]
    chosen = []
    for _ in range(n_lines):
        cat = random.choices(list(CAT_WEIGHT), weights=list(CAT_WEIGHT.values()))[0]
        chosen.append(random.choice(by_cat[cat]))
    for a, b, p in BUNDLES:
        if any(c[1] == a for c in chosen) and random.random() < p:
            chosen.append(by_name[b])
    seen = set()
    for p in chosen:
        if p[0] in seen:
            continue
        seen.add(p[0])
        iid += 1
        qty = random.choices([1, 2, 3], weights=[80, 15, 5])[0]
        price = round(p[3] * random.choice([1.0, 1.0, 1.0, 0.95, 0.9, 0.85]), 2)  # occasional discounts
        item_rows.append((iid, oid, p[0], qty, price))
        if status == "completed" and random.random() < RETURN_P[p[2]]:
            rid += 1
            rd = d + timedelta(days=random.randint(3, 14))
            return_rows.append((rid, iid, min(rd, END + timedelta(days=14)).isoformat(),
                                random.choice(RETURN_REASONS[p[2]])))


for cid, sdate, city, ch in customers:
    cfg = CHANNELS[ch]
    signup = date.fromisoformat(sdate)
    if random.random() > cfg["p_first"]:
        continue
    first = signup + timedelta(days=random.randint(0, 14))
    if first > END:
        continue
    make_order(cid, first)
    life_days = exp_sample(cfg["life"]) * 30.4
    t = 0.0
    mean_gap = 30.4 / cfg["rate"]
    while True:
        t += exp_sample(mean_gap)
        if t > life_days:
            break
        d = first + timedelta(days=int(t) + 1)
        if d > END:
            break
        if random.random() < season_mult(d) / 1.5:   # thinning for seasonality
            make_order(cid, d)

# --------------------------------------------------------- marketing spend
months = []
y, m = 2024, 1
while (y, m) <= (2025, 12):
    months.append(f"{y}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
acq = {}
for cid, sdate, city, ch in customers:
    acq[(sdate[:7], ch)] = acq.get((sdate[:7], ch), 0) + 1
spend_rows = []
for mo in months:
    for ch, cfg in CHANNELS.items():
        n = acq.get((mo, ch), 0)
        spend = n * cfg["cac"] * random.uniform(0.85, 1.15) + (3000 if ch != "Organic Search" else 1000)
        spend_rows.append((mo, ch, round(spend, 2)))

# ------------------------------------------------------------------ write
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
with open(os.path.join(ROOT, "sql", "schema.sql")) as f:
    con.executescript(f.read())
con.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers)
con.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)
con.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", order_rows)
con.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", item_rows)
con.executemany("INSERT INTO returns VALUES (?,?,?,?)", return_rows)
con.executemany("INSERT INTO marketing_spend VALUES (?,?,?)", spend_rows)
con.commit()

for table in ["customers", "products", "orders", "order_items", "returns", "marketing_spend"]:
    cur = con.execute(f"SELECT * FROM {table}")
    cols = [c[0] for c in cur.description]
    with open(os.path.join(CSV_DIR, f"{table}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(cur.fetchall())
    n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {n:,} rows")
con.close()
