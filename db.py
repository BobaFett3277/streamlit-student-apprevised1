import psycopg2
import streamlit as st

@st.cache_resource
def get_connection():
    """Returns a cached connection using the URL stored in Streamlit Secrets.
    Using @st.cache_resource ensures one connection is shared across all reruns
    instead of opening a new one every time Streamlit re-executes the page.
    """
    return psycopg2.connect(st.secrets["DB_URL"])
