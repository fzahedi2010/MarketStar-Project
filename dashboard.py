import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="داشبورد فروش MarketStar", layout="wide")
st.title("📊 داشبورد تحلیل فروش - تیم MarketStar (داده‌های استاندارد)")

DB_PATH = r"D:\MarketStar\retail_oltp.db"

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    query_channel = """
        SELECT ds.channel, SUM(fs.quantity * (fs.unit_price_minor - fs.unit_discount_minor)) as total_sales
        FROM fact_sales fs
        JOIN dim_store ds ON fs.store_sk = ds.store_sk
        GROUP BY ds.channel
    """
    query_category = """
        SELECT dp.category, SUM(fs.quantity * (fs.unit_price_minor - fs.unit_discount_minor)) as total_sales
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_sk = dp.product_sk
        GROUP BY dp.category
    """
    df_channel = pd.read_sql_query(query_channel, conn)
    df_category = pd.read_sql_query(query_category, conn)
    conn.close()
    return df_channel, df_category

df_channel, df_category = load_data()

# تعریف رنگ‌ها برای نمودارها
colors_channel = ['#FF5733', '#33FF57', '#3357FF', '#F333FF']
colors_category = ['#FFC300', '#DAF7A6', '#FF5733', '#C70039']

col1, col2 = st.columns(2)

with col1:
    st.subheader("فروش بر اساس کانال")
    # استفاده از altair برای رنگ‌آمیزی
    import altair as alt
    chart = alt.Chart(df_channel).mark_bar().encode(
        x=alt.X('channel', sort=None),
        y='total_sales',
        color=alt.Color('channel', scale=alt.Scale(range=colors_channel), legend=None)
    ).properties(height=400)
    st.altair_chart(chart, use_container_width=True)

with col2:
    st.subheader("فروش بر اساس دسته‌بندی")
    chart2 = alt.Chart(df_category).mark_bar().encode(
        x=alt.X('category', sort=None),
        y='total_sales',
        color=alt.Color('category', scale=alt.Scale(range=colors_category), legend=None)
    ).properties(height=400)
    st.altair_chart(chart2, use_container_width=True)

st.subheader("جدول داده‌ها")
st.dataframe(df_category)