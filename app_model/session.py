"""Manage user login sessions and protect app pages."""

import streamlit as st


def init_session():
    """Set the default session values."""

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if "username" not in st.session_state:
        st.session_state["username"] = ""

    if "role" not in st.session_state:
        st.session_state["role"] = ""


def log_in(username, role):
    """Store the details of the logged-in user."""

    st.session_state["username"] = username
    st.session_state["role"] = role
    st.session_state["logged_in"] = True


def log_out():
    """Clear the user's login details."""

    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Prevent users from accessing protected pages."""

    init_session()

    # Stop the page if the user is not logged in
    if not st.session_state["logged_in"]:
        st.warning("Please log in first to access this page.")
        st.info("Return to the main page to log in.")
        st.stop()

    # Display account information in the sidebar
    st.sidebar.subheader("Your account")
    st.sidebar.write("Username:", st.session_state["username"])
    st.sidebar.write("Role:", st.session_state["role"])

    # Allow users to log out from any protected page
    if st.sidebar.button("Log out"):
        log_out()
        st.rerun()