import streamlit as st
import pandas as pd
from db import get_connection
from auth import require_staff_login

st.set_page_config(page_title="Kitchen", layout="wide")
require_staff_login()

st.title("🍳 Kitchen Display")
conn = get_connection()
cur = conn.cursor()

cur.execute("""
    SELECT SUM(oli.quantity * m.price)
    FROM order_line_items oli
    JOIN menu_items m ON oli.item_id = m.id
    JOIN orders o ON oli.order_id = o.id
    WHERE o.status = 'Completed'
""")
total_revenue = cur.fetchone()[0] or 0.0
st.metric("Revenue (completed orders)", f"${total_revenue:.2f}")

st.divider()
st.subheader("🔥 Pending orders")

cur.execute("""
    SELECT o.id, o.customer_name, m.name, oli.quantity, oli.special_requests
    FROM orders o
    JOIN order_line_items oli ON o.id = oli.order_id
    JOIN menu_items m ON oli.item_id = m.id
    WHERE o.status = 'Pending'
    ORDER BY o.id ASC
""")
pending_data = cur.fetchall()

if not pending_data:
    st.success("All caught up! No pending orders.")
else:
    orders_dict = {}
    for oid, cust_name, item, qty, req in pending_data:
        if oid not in orders_dict:
            orders_dict[oid] = {"name": cust_name, "items": []}
        orders_dict[oid]["items"].append(f"{qty}x {item} (Notes: {req or 'None'})")

    for oid, details in orders_dict.items():
        with st.container(border=True):
            col_info, col_btn = st.columns([3, 1])
            with col_info:
                st.write(f"### Order #{oid} — {details['name']}")
                for item in details["items"]:
                    st.write(f"- {item}")
            with col_btn:
                if st.button("✅ Mark done", key=f"done_{oid}"):
                    cur.execute("UPDATE orders SET status = 'Completed' WHERE id = %s", (oid,))
                    conn.commit()
                    st.toast(f"Order #{oid} completed!")
                    st.rerun()

st.divider()
st.subheader("✅ Recently completed")
df = pd.read_sql_query("""
    SELECT id, customer_name, order_date
    FROM orders
    WHERE status = 'Completed'
    ORDER BY order_date DESC
    LIMIT 5
""", conn)
st.dataframe(df, use_container_width=True)
