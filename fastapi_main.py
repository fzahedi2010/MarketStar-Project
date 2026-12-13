from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
import pandas as pd

app = FastAPI(title="MarketStar Analytics API", version="1.0")

DB_URL = "postgresql://retail_user:retail_pass@localhost:5432/retail_oltp"
engine = create_engine(DB_URL)

@app.get("/health")
def health_check():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/net_sales_by_channel")
def net_sales_by_channel():
    query = """
        SELECT ds.channel, 
               SUM(fs.quantity * (fs.unit_price_minor - fs.unit_discount_minor)) as gross_sales
        FROM fact_sales fs
        JOIN dim_store ds ON fs.store_sk = ds.store_sk
        GROUP BY ds.channel
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/analytics/gross_profit_by_category")
def gross_profit_by_category():
    query = """
        SELECT dp.category, 
               SUM(fs.quantity * (fs.unit_price_minor - fs.unit_discount_minor)) as net_sales,
               SUM(fs.quantity * fs.unit_cost_minor) as net_cost,
               SUM(fs.quantity * (fs.unit_price_minor - fs.unit_discount_minor)) - SUM(fs.quantity * fs.unit_cost_minor) as gross_profit
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_sk = dp.product_sk
        GROUP BY dp.category
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/analytics/return_rate_by_batch")
def return_rate_by_batch():
    query = """
        SELECT 
            CASE 
                WHEN fs.order_ts < '2025-01-21' THEN 'Batch 1'
                WHEN fs.order_ts < '2025-02-10' THEN 'Batch 2'
                ELSE 'Batch 3'
            END as batch_name,
            SUM(fr.quantity) as returned_units,
            SUM(fs.quantity) as sold_units,
            (SUM(fr.quantity) * 100.0 / SUM(fs.quantity)) as return_rate_percent
        FROM fact_sales fs
        LEFT JOIN fact_returns fr ON fs.line_id = fr.line_id
        GROUP BY batch_name
        ORDER BY batch_name
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/analytics/distinct_counts")
def distinct_counts():
    query = """
        SELECT 
            COUNT(DISTINCT line_id) as total_lines,
            COUNT(DISTINCT customer_sk) as distinct_customers
        FROM fact_sales
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")