import streamlit as st
import pandas as pd
from db import get_connection

st.set_page_config(page_title="Order Now", page_icon="🌮", layout="wide")
st.title("🌮 The Taco Shack — Order Now")

if "cart" not in st.session_state:
    st.session_state.cart = []

conn = get_connection()
cur = conn.cursor()

# Pull active menu items grouped by category
cur.execute("""
    SELECT id, name, price, category
    FROM menu_items
    WHERE is_active = true
    ORDER BY category, name
""")
menu_data = cur.fetchall()
menu_items = {row[1]: {"id": row[0], "price": float(row[2]), "cat": row[3]} for row in menu_data}

# --- ADD TO CART ---
st.subheader("Menu")
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    item_choice = st.selectbox("Select item", options=list(menu_items.keys()))
with col2:
    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
with col3:
    st.write("")
    if st.button("Add to cart 🛒", use_container_width=True):
        item_details = menu_items[item_choice]
        st.session_state.cart.append({
            "id": item_details["id"],
            "name": item_choice,
            "quantity": quantity,
            "price": item_details["price"],
            "subtotal": item_details["price"] * quantity,
        })
        st.toast(f"Added {item_choice}!")

st.divider()

# --- CART ---
st.subheader("Your cart")

if not st.session_state.cart:
    st.info("Your cart is empty. Add some tacos!")
else:
    df_cart = pd.DataFrame(st.session_state.cart)
    st.table(df_cart[["name", "quantity", "price", "subtotal"]])
    grand_total = df_cart["subtotal"].sum()
    st.markdown(f"### Grand Total: ${grand_total:.2f}")

    with st.form("checkout_form"):
        customer_name = st.text_input("Your name *")
        notes = st.text_area("Special requests / notes")
        submit = st.form_submit_button("Place order")

        if submit:
            if not customer_name.strip():
                st.error("Please enter your name to confirm the order.")
            else:
                try:
                    cur.execute(
                        "INSERT INTO orders (customer_name, status) VALUES (%s, 'Pending') RETURNING id",
                        (customer_name,),
                    )
                    order_id = cur.fetchone()[0]

                    for item in st.session_state.cart:
                        cur.execute(
                            """INSERT INTO order_line_items (order_id, item_id, quantity, special_requests)
                               VALUES (%s, %s, %s, %s)""",
                            (order_id, item["id"], item["quantity"], notes),
                        )

                    conn.commit()
                    st.success(f"Order #{order_id} placed for {customer_name}. Thanks!")
                    st.session_state.cart = []
                except Exception as e:
                    conn.rollback()
                    st.error(f"Something went wrong: {e}")

if st.button("Clear cart 🗑️"):
    st.session_state.cart = []
    st.rerun()
