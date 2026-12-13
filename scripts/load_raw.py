import pandas as pd
import os
import traceback
from sqlalchemy import create_engine, text

DB_USER = "retail_user"
DB_PASS = "retail_pass"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "retail_oltp"

DB_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DB_URL)

BASE_DIR = r"D:\MarketStar"
SQL_PATH = os.path.join(BASE_DIR, "sql", "01_raw_ddl_postgres.sql")
DATA_PATH = os.path.join(BASE_DIR, "data", "standard")

def setup_database():
    print("Creating tables in PostgreSQL...")
    with engine.connect() as conn:
        with open(SQL_PATH, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        conn.execute(text(sql_script)) 
        conn.commit()
    print("Tables created successfully!")

def load_data():
    print("Loading data...")
    
    print("Loading customers...")
    pd.read_csv(os.path.join(DATA_PATH, "customers.csv")).to_sql('raw_customers', engine, if_exists='replace', index=False)
    print("Loading products...")
    pd.read_csv(os.path.join(DATA_PATH, "products.csv")).to_sql('raw_products', engine, if_exists='replace', index=False)
    print("Loading stores...")
    pd.read_csv(os.path.join(DATA_PATH, "stores.csv")).to_sql('raw_stores', engine, if_exists='replace', index=False)
    
    print("Loading customer changes...")
    changes_df = pd.read_csv(os.path.join(DATA_PATH, "customer_changes.csv"))
    changes_df['effective_ts'] = pd.to_datetime(changes_df['effective_ts'])
    changes_df.to_sql('customer_changes', engine, if_exists='replace', index=False)
    
    print("Loading POS data...")
    for batch in ['01', '02', '03']:
        file_name = f"pos_batch_{batch}.csv.gz"
        file_path = os.path.join(DATA_PATH, file_name)
        if os.path.exists(file_path):
            df = pd.read_csv(file_path, compression='gzip')
            df['order_ts'] = pd.to_datetime(df['order_ts'])
            df.to_sql('raw_sales', engine, if_exists='append', index=False)
            print(f"Loaded {file_name}")
            
    print("Loading Returns data...")
    for batch in ['01', '02', '03']:
        file_name = f"returns_batch_{batch}.csv.gz"
        file_path = os.path.join(DATA_PATH, file_name)
        if os.path.exists(file_path):
            df = pd.read_csv(file_path, compression='gzip')
            df['return_ts'] = pd.to_datetime(df['return_ts'])
            df.to_sql('raw_returns', engine, if_exists='append', index=False)
            print(f"Loaded {file_name}")

if __name__ == "__main__":
    try:
        setup_database()
        load_data()
        print("All data loaded successfully to PostgreSQL!")
    except Exception as e:
        print("\n--- ERROR DETAILS ---")
        traceback.print_exc()
        print("---------------------\n")