-- ShopKart sample database (fictional Indian e-commerce company)
-- Dialect: SQLite 3.25+ (window functions required). Amounts are in INR.

DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS marketing_spend;

CREATE TABLE customers (
    customer_id          INTEGER PRIMARY KEY,
    signup_date          TEXT NOT NULL,            -- YYYY-MM-DD
    city                 TEXT NOT NULL,
    acquisition_channel  TEXT NOT NULL             -- Organic Search, Paid Search, Paid Social, Referral, Influencer
);

CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    price         REAL NOT NULL,                   -- list price per unit
    unit_cost     REAL NOT NULL                    -- cost of goods per unit
);

CREATE TABLE orders (
    order_id        INTEGER PRIMARY KEY,
    customer_id     INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date      TEXT NOT NULL,                 -- YYYY-MM-DD
    status          TEXT NOT NULL,                 -- completed, cancelled
    payment_method  TEXT NOT NULL                  -- UPI, COD, Card, Wallet, NetBanking
);

CREATE TABLE order_items (
    order_item_id  INTEGER PRIMARY KEY,
    order_id       INTEGER NOT NULL REFERENCES orders(order_id),
    product_id     INTEGER NOT NULL REFERENCES products(product_id),
    quantity       INTEGER NOT NULL,
    unit_price     REAL NOT NULL                   -- price actually charged per unit
);

CREATE TABLE returns (
    return_id      INTEGER PRIMARY KEY,
    order_item_id  INTEGER NOT NULL REFERENCES order_items(order_item_id),
    return_date    TEXT NOT NULL,
    reason         TEXT NOT NULL
);

CREATE TABLE marketing_spend (
    month    TEXT NOT NULL,                        -- YYYY-MM
    channel  TEXT NOT NULL,
    spend    REAL NOT NULL,
    PRIMARY KEY (month, channel)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_items_order ON order_items(order_id);
CREATE INDEX idx_items_product ON order_items(product_id);
