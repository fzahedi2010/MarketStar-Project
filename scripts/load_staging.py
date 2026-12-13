import os
from sqlalchemy import create_engine, text

DB_USER = "retail_user"
DB_PASS = "retail_pass"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "retail_oltp"

DB_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DB_URL)

BASE_DIR = r"D:\MarketStar"
SQL_PATH = os.path.join(BASE_DIR, "sql", "02_staging_ddl_postgres.sql")

def load_staging():
    print("Starting staging in PostgreSQL...")
    with engine.connect() as conn:
        with open(SQL_PATH, 'r', encoding='utf-8') as f:
            conn.execute(text(f.read()))
        conn.commit()
        
        print("Clearing staging tables...")
        conn.execute(text("TRUNCATE TABLE stg_customers, stg_products, stg_stores, stg_sales, stg_returns CASCADE"))
        conn.commit()
        
        print("Moving data...")
        conn.execute(text("INSERT INTO stg_customers SELECT * FROM raw_customers"))
        conn.execute(text("INSERT INTO stg_products SELECT * FROM raw_products"))
        conn.execute(text("INSERT INTO stg_stores SELECT * FROM raw_stores"))
        conn.execute(text("INSERT INTO stg_sales SELECT * FROM raw_sales WHERE quantity > 0 AND product_id IS NOT NULL AND customer_id IS NOT NULL"))
        conn.execute(text("INSERT INTO stg_returns SELECT * FROM raw_returns WHERE quantity > 0"))
        conn.commit()
        
        res_sales = conn.execute(text("SELECT COUNT(*) FROM stg_sales")).fetchone()[0]
        res_returns = conn.execute(text("SELECT COUNT(*) FROM stg_returns")).fetchone()[0]
        print(f"Sales in staging: {res_sales}")
        print(f"Returns in staging: {res_returns}")
        
    print("Staging complete!")

if __name__ == "__main__":
    load_staging()