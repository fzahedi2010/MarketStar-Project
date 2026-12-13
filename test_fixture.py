import pandas as pd
import os
import psycopg2

DB_URL = "dbname=retail_oltp user=retail_user password=retail_pass host=localhost port=5432"
BASE_DIR = r"D:\MarketStar"
FIXTURE_PATH = os.path.join(BASE_DIR, "data", "standard", "quality_fixture.jsonl")

def test_fixture():
    print("[INFO] Loading fixture records...")
    df = pd.read_json(FIXTURE_PATH, lines=True)
    
    valid = 0
    duplicate = 0
    rejected = 0
    
    seen_ids = set()
    
    # اتصال مستقیم با psycopg2
    conn = psycopg2.connect(DB_URL)
    cursor = conn.cursor()
    
    for _, row in df.iterrows():
        # 1. چک کردن تکراری بودن
        if row['line_id'] in seen_ids:
            duplicate += 1
            continue
        seen_ids.add(row['line_id'])
        
        # 2. چک کردن اعتبار داده‌ها
        if row['quantity'] <= 0 or row['product_id'] == 'UNKNOWN' or pd.isna(row['customer_id']):
            rejected += 1
            continue
        
        # 3. چک کردن اینکه محصول و مشتری وجود دارن
        cursor.execute("SELECT 1 FROM dim_product WHERE product_id = %s", (row['product_id'],))
        prod_check = cursor.fetchone()
        
        cursor.execute("SELECT 1 FROM dim_customer WHERE customer_id = %s", (row['customer_id'],))
        cust_check = cursor.fetchone()
        
        if not prod_check or not cust_check:
            rejected += 1
            continue
            
        valid += 1
        
    # بستن اتصال به صورت دستی
    cursor.close()
    conn.close()
            
    print(f"[RESULT] valid={valid}, duplicate={duplicate}, rejected={rejected}")
    
    if valid == 1 and duplicate == 1 and rejected == 3:
        print("\n✅ PASS: Fixture result matches acceptance test (1 valid, 1 duplicate, 3 rejected)\n")
    else:
        print("\n❌ FAIL: Fixture result does not match acceptance test\n")

if __name__ == "__main__":
    test_fixture()