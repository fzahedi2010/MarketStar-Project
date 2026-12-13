-- جدول ابعادی مشتری (با پشتیبانی از SCD Type 2)
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_sk INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id VARCHAR(20),
    segment VARCHAR(20),
    region VARCHAR(20),
    valid_from TIMESTAMP,
    valid_to TIMESTAMP,
    is_current INTEGER
);

-- جدول ابعادی محصول
CREATE TABLE IF NOT EXISTS dim_product (
    product_sk INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id VARCHAR(20),
    category VARCHAR(50),
    product_name VARCHAR(100)
);

-- جدول ابعادی فروشگاه
CREATE TABLE IF NOT EXISTS dim_store (
    store_sk INTEGER PRIMARY KEY AUTOINCREMENT,
    store_id VARCHAR(10),
    channel VARCHAR(20),
    region VARCHAR(20)
);

-- جدول Fact فروش
CREATE TABLE IF NOT EXISTS fact_sales (
    line_id VARCHAR(20) PRIMARY KEY,
    customer_sk INTEGER,
    product_sk INTEGER,
    store_sk INTEGER,
    order_ts TIMESTAMP,
    quantity INTEGER,
    unit_price_minor INTEGER,
    unit_discount_minor INTEGER,
    unit_cost_minor INTEGER
);

-- جدول Fact مرجوعی
CREATE TABLE IF NOT EXISTS fact_returns (
    return_id VARCHAR(20) PRIMARY KEY,
    line_id VARCHAR(20),
    return_ts TIMESTAMP,
    quantity INTEGER
);