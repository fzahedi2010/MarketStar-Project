
-- ساخت جدول خام مشتریان
CREATE TABLE IF NOT EXISTS raw_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    segment VARCHAR(20),
    region VARCHAR(20)
);

-- ساخت جدول خام محصولات
CREATE TABLE IF NOT EXISTS raw_products (
    product_id VARCHAR(20) PRIMARY KEY,
    category VARCHAR(50),
    product_name VARCHAR(100)
);

-- ساخت جدول خام فروشگاه‌ها
CREATE TABLE IF NOT EXISTS raw_stores (
    store_id VARCHAR(10) PRIMARY KEY,
    channel VARCHAR(20),
    region VARCHAR(20)
);

-- ساخت جدول خام فروش (حضوری و آنلاین)
CREATE TABLE IF NOT EXISTS raw_sales (
    line_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(30),
    order_ts TIMESTAMP,
    customer_id VARCHAR(20),
    product_id VARCHAR(20),
    store_id VARCHAR(10),
    quantity INTEGER,
    unit_price_minor INTEGER,
    unit_discount_minor INTEGER,
    unit_cost_minor INTEGER
);

-- ساخت جدول خام مرجوعی‌ها
CREATE TABLE IF NOT EXISTS raw_returns (
    return_id VARCHAR(20) PRIMARY KEY,
    line_id VARCHAR(20),
    return_ts TIMESTAMP,
    quantity INTEGER
);

-- ساخت جدول‌های Staging
CREATE TABLE IF NOT EXISTS stg_customers AS SELECT * FROM raw_customers WHERE 1=0;
CREATE TABLE IF NOT EXISTS stg_products AS SELECT * FROM raw_products WHERE 1=0;
CREATE TABLE IF NOT EXISTS stg_stores AS SELECT * FROM raw_stores WHERE 1=0;
CREATE TABLE IF NOT EXISTS stg_sales AS SELECT * FROM raw_sales WHERE 1=0;
CREATE TABLE IF NOT EXISTS stg_returns AS SELECT * FROM raw_returns WHERE 1=0;

-- ساخت جدول تغییرات مشتری
CREATE TABLE IF NOT EXISTS customer_changes (
    customer_id VARCHAR(20),
    segment VARCHAR(20),
    effective_ts TIMESTAMP
);