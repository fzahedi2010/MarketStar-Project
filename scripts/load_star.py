import pandas as pd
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
SQL_PATH = os.path.join(BASE_DIR, "sql", "03_star_ddl_postgres.sql")
DATA_PATH = os.path.join(BASE_DIR, "data", "standard")

def load_star():
    print("Loading Star Schema in PostgreSQL...")
    with engine.connect() as conn:
        with open(SQL_PATH, 'r', encoding='utf-8') as f:
            conn.execute(text(f.read()))
        conn.commit()
        
        print("Clearing star tables...")
        conn.execute(text("TRUNCATE TABLE dim_customer, dim_product, dim_store, fact_sales, fact_returns CASCADE"))
        conn.commit()
        
        print("Loading Dimensions...")
        conn.execute(text("INSERT INTO dim_product (product_id, category, product_name) SELECT product_id, category, product_name FROM stg_products"))
        conn.execute(text("INSERT INTO dim_store (store_id, channel, region) SELECT store_id, channel, region FROM stg_stores"))
        
        print("Loading Customer SCD2...")
        conn.execute(text("""
            INSERT INTO dim_customer (customer_id, segment, region, valid_from, valid_to, is_current)
            SELECT customer_id, segment, region, '2025-01-01 00:00:00', '9999-12-31 23:59:59', 1
            FROM stg_customers
        """))
        
        changes_df = pd.read_csv(os.path.join(DATA_PATH, "customer_changes.csv"))
        change_ids = list(changes_df['customer_id'].tolist())
        
        if change_ids:
            query = text("""
                UPDATE dim_customer 
                SET valid_to = '2025-01-21 00:00:00', is_current = 0
                WHERE customer_id = ANY(:ids) AND is_current = 1
            """)
            conn.execute(query, {"ids": change_ids})
        
        for _, row in changes_df.iterrows():
            conn.execute(text("""
                INSERT INTO dim_customer (customer_id, segment, region, valid_from, valid_to, is_current)
                SELECT CAST(:cid AS VARCHAR), CAST(:seg AS VARCHAR), region, '2025-01-21 00:00:00', '9999-12-31 23:59:59', 1
                FROM dim_customer WHERE customer_id = CAST(:cid AS VARCHAR) AND is_current = 0 LIMIT 1
            """), {"cid": row['customer_id'], "seg": row['segment']})
            
        print("Loading Fact Sales...")
        sales_df = pd.read_sql("SELECT * FROM stg_sales", conn)
        
        prod_map = pd.read_sql("SELECT product_id, product_sk FROM dim_product", conn).set_index('product_id')['product_sk'].to_dict()
        store_map = pd.read_sql("SELECT store_id, store_sk FROM dim_store", conn).set_index('store_id')['store_sk'].to_dict()
        
        sales_df['product_sk'] = sales_df['product_id'].map(prod_map)
        sales_df['store_sk'] = sales_df['store_id'].map(store_map)

        customer_map = {}
        result = conn.execute(text("SELECT customer_id, customer_sk, valid_from, valid_to FROM dim_customer"))
        for row in result.fetchall():
            if row[0] not in customer_map:
                customer_map[row[0]] = []
            customer_map[row[0]].append((row[1], row[2], row[3]))
            
        def find_cust_sk(row):
            if row['customer_id'] in customer_map:
                for sk, vf, vt in customer_map[row['customer_id']]:
                    if vf <= row['order_ts'] < vt:
                        return sk
            return None

        sales_df['customer_sk'] = sales_df.apply(find_cust_sk, axis=1)
        
        sales_df[['line_id', 'customer_sk', 'product_sk', 'store_sk', 'order_ts', 'quantity', 'unit_price_minor', 'unit_discount_minor', 'unit_cost_minor']].to_sql('fact_sales', conn, if_exists='append', index=False)
        
        print("Loading Fact Returns...")
        conn.execute(text("INSERT INTO fact_returns SELECT * FROM stg_returns"))
        
        conn.commit()
        
        res_sales = conn.execute(text("SELECT COUNT(*) FROM fact_sales")).fetchone()[0]
        res_returns = conn.execute(text("SELECT COUNT(*) FROM fact_returns")).fetchone()[0]
        res_customer = conn.execute(text("SELECT COUNT(*) FROM dim_customer")).fetchone()[0]
        print(f"Fact Sales rows: {res_sales}")
        print(f"Fact Returns rows: {res_returns}")
        print(f"Dim Customer rows: {res_customer}")
        
    print("Star Schema complete!")

if __name__ == "__main__":
    load_star()