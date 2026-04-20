import streamlit as st
import pandas as pd
from db import get_connection
from auth import require_staff_login

st.set_page_config(page_title="Sales Archive", layout="wide")
require_staff_login()

st.title("📈 Sales Archive")
conn = get_connection()
cur = conn.cursor()

st.subheader("Search past orders")
col1, col2 = st.columns(2)

with col1:
    search_term = st.text_input("Search by customer name")
with col2:
    status_filter = st.selectbox("Filter by status", ["All", "Completed", "Pending", "Cancelled"])

query = """
    SELECT o.id, o.customer_name, o.status, o.order_date,
           SUM(oli.quantity * m.price) AS order_total
    FROM orders o
    LEFT JOIN order_line_items oli ON o.id = oli.order_id
    LEFT JOIN menu_items m ON oli.item_id = m.id
"""
conditions, params = [], []

if search_term:
    conditions.append("o.customer_name ILIKE %s")
    params.append(f"%{search_term}%")
if status_filter != "All":
    conditions.append("o.status = %s")
    params.append(status_filter)
if conditions:
    query += " WHERE " + " AND ".join(conditions)
query += " GROUP BY o.id ORDER BY o.order_date DESC"

df = pd.read_sql_query(query, conn, params=params)

if df.empty:
    st.info("No orders found.")
else:
    df["order_total"] = df["order_total"].fillna(0).map("${:,.2f}".format)
    st.dataframe(df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Lifetime statistics")

cur.execute("""
    SELECT
        COUNT(id) AS total_orders,
        (SELECT SUM(oli.quantity * m.price)
         FROM order_line_items oli
         JOIN menu_items m ON oli.item_id = m.id
         JOIN orders o ON o.id = oli.order_id
         WHERE o.status = 'Completed') AS total_revenue
    FROM orders
""")
stats = cur.fetchone()

s1, s2 = st.columns(2)
s1.metric("Lifetime orders", stats[0])
s2.metric("Lifetime revenue", f"${(stats[1] or 0):,.2f}")
