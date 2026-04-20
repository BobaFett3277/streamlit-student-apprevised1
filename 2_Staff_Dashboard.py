import streamlit as st
import pandas as pd
from db import get_connection
from auth import require_staff_login, staff_logout

st.set_page_config(page_title="Staff Dashboard", page_icon="🔐", layout="wide")

require_staff_login()

st.title("🔐 Staff Dashboard")

if st.button("Log out"):
    staff_logout()
    st.rerun()

conn = get_connection()
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM orders")
order_count = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM menu_items WHERE is_active = true")
item_count = cur.fetchone()[0]

cur.execute("""
    SELECT SUM(oli.quantity * m.price)
    FROM order_line_items oli
    JOIN menu_items m ON oli.item_id = m.id
    JOIN orders o ON oli.order_id = o.id
    WHERE o.status = 'Completed'
""")
revenue = cur.fetchone()[0] or 0.0

col1, col2, col3 = st.columns(3)
col1.metric("Total orders", order_count)
col2.metric("Active menu items", item_count)
col3.metric("Revenue (completed)", f"${revenue:,.2f}")

st.divider()

st.subheader("Quick links")
link_col1, link_col2, link_col3 = st.columns(3)
with link_col1:
    st.page_link("pages/3_Manage_Menu.py", label="Manage menu", icon="📋", use_container_width=True)
with link_col2:
    st.page_link("pages/4_Kitchen.py", label="Kitchen display", icon="🍳", use_container_width=True)
with link_col3:
    st.page_link("pages/5_Sales_Archive.py", label="Sales archive", icon="📈", use_container_width=True)

st.divider()

st.subheader("Recent orders")
df = pd.read_sql_query(
    "SELECT id, customer_name, status, order_date FROM orders ORDER BY order_date DESC LIMIT 10",
    conn,
)
st.dataframe(df, use_container_width=True, hide_index=True)
