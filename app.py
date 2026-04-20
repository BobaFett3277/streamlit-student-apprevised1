import streamlit as st

st.set_page_config(page_title="Taco Shack", page_icon="🌮", layout="centered")

st.title("🌮 Welcome to Taco Shack")
st.write("What brings you in today?")

col1, col2 = st.columns(2)

with col1:
    st.page_link("pages/1_Order.py", label="Place an Order", icon="🛒", use_container_width=True)
    st.caption("Browse the menu and place your order.")

with col2:
    st.page_link("pages/2_Staff_Dashboard.py", label="Staff Area", icon="🔐", use_container_width=True)
    st.caption("Kitchen, menu management, and sales.")
