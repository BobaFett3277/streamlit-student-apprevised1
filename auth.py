import streamlit as st

def require_staff_login():
    """
    Call this at the top of any staff-only page.
    If the user is not authenticated, shows a login form and stops the page.
    Returns True only if they are logged in.
    """
    if st.session_state.get("staff_authenticated"):
        return True

    st.warning("This page is for staff only.")

    with st.form("staff_login_form"):
        password = st.text_input("Staff password", type="password")
        submitted = st.form_submit_button("Log in")

        if submitted:
            if password == st.secrets["STAFF_PASSWORD"]:
                st.session_state["staff_authenticated"] = True
                st.rerun()
            else:
                st.error("Incorrect password.")

    st.stop()


def staff_logout():
    """Call this to log out and clear the session."""
    st.session_state["staff_authenticated"] = False
