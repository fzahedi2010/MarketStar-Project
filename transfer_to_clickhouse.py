import pandas as pd
from sqlalchemy import create_engine
from clickhouse_driver import Client

# اتصال به پستگرس
pg_engine = create_engine("postgresql://retail_user:retail_pass@localhost:5432/retail_oltp")

# اتصال به ClickHouse
ch_client = Client(host='localhost', port=9000, user='default', password='')

def transfer_data():
    print("Reading data from PostgreSQL...")
    df = pd.read_sql("SELECT line_id, customer_sk, product_sk, store_sk, order_ts, quantity, unit_price_minor, unit_discount_minor, unit_cost_minor FROM fact_sales LIMIT 10000", pg_engine)
    
    print(f"Transferring {len(df)} rows to ClickHouse...")
    
    # تبدیل ستون order_ts به فرمت مورد نیاز ClickHouse
    df['order_ts'] = pd.to_datetime(df['order_ts'])
    
    # درج داده‌ها در ClickHouse
    ch_client.execute('INSERT INTO fact_sales_olap VALUES', df.to_dict('records'))
    
    print("Data transferred successfully!")

if __name__ == "__main__":
    transfer_data()