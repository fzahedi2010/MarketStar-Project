CREATE TABLE IF NOT EXISTS dim_customer (
    customer_sk SERIAL PRIMARY KEY,
    customer_id VARCHAR(20),
    segment VARCHAR(20),
    region VARCHAR(20),
    valid_from TIMESTAMP,
    valid_to TIMESTAMP,
    is_current INTEGER
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_sk SERIAL PRIMARY KEY,
    product_id VARCHAR(20),
    category VARCHAR(50),
    product_name VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS dim_store (
    store_sk SERIAL PRIMARY KEY,
    store_id VARCHAR(10),
    channel VARCHAR(20),
    region VARCHAR(20)
);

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

CREATE TABLE IF NOT EXISTS fact_returns (
    return_id VARCHAR(20) PRIMARY KEY,
    line_id VARCHAR(20),
    return_ts TIMESTAMP,
    quantity INTEGER
);