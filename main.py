"""Home page for user registration and login."""

import streamlit as st

from pathlib import Path
from app_model.records import load_csv
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import (
    get_user,
    login_user,
    register_user,
    create_recovery_code,
    reset_password
)

st.set_page_config(page_title="CST1510 Data App", layout="wide")

init_session()

conn = connect_database()
create_user_table(conn)
# Load the dataset if the records table does not exist
table = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='records'"
).fetchone()

if table is None:
    csv_file = Path(__file__).parent / "DATA" / "raw.csv"
    load_csv(conn, csv_file)

st.title("CST1510 Data App")
st.write("Welcome to the interactive data dashboard.")

# Display the home page for logged-in users
if st.session_state["logged_in"]:

    st.success(f"You are logged in as {st.session_state['username']}.")

    st.write("Use the sidebar to explore and manage the data.")
    st.write("Account role:", st.session_state["role"])
    # Allow existing users to create a recovery code
    user = get_user(conn, st.session_state["username"])

    if user is not None and user[4] is None:
        st.info("You have not set up a recovery code yet.")

        if st.button("Generate recovery code"):
            code = create_recovery_code(
                conn, st.session_state["username"]
            )
            st.warning("Save your recovery code somewhere safe.")
            st.code(code)

    if st.button("Log out"):
        log_out()
        conn.close()
        st.rerun()

else:
    login_tab, register_tab, reset_tab = st.tabs(
    ["Log in", "Register", "Forgot Password"]
)

    # Login form
    with login_tab:
        st.subheader("Log in to your account")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        if submitted:
            if not username.strip() or not password:
                st.error("Please complete all fields.")
            else:
                ok, message = login_user(conn, username, password)

                if ok:
                    user = get_user(conn, username.strip())
                    log_in(user[1], user[3])
                    conn.close()
                    st.rerun()
                else:
                    st.error(message)

    # Registration form
    with register_tab:
        st.subheader("Create an account")
        st.info(
             "Your password must contain at least 8 characters, "
             "including an uppercase letter, a lowercase letter, "
             "a number and a special character."
      )

        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")

        if registered:
            if not new_name.strip() or not new_password or not confirm:
                st.error("Please complete all fields.")

            elif new_password != confirm:
                st.error("The two passwords do not match.")

            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                ok, message = register_user(conn, new_name, new_password)

                if ok:
                    st.success(message)

                    code = create_recovery_code(conn, new_name.strip())

                    st.warning("Save your recovery code somewhere safe.")
                    st.code(code)

                    st.info("You can now log in using your account.")
                else:
                    st.error(message)

        # Password reset form
        with reset_tab:
            st.subheader("Reset your password")
            st.info("Enter your username and recovery code.")

            with st.form("reset_form"):
                reset_name = st.text_input("Username")
                recovery_code = st.text_input(
                    "Recovery code", type="password"
                )
                reset_pass = st.text_input(
                    "New password", type="password"
                )
                reset_confirm = st.text_input(
                    "Confirm new password", type="password"
                )
                reset_submitted = st.form_submit_button("Reset password")

            if reset_submitted:
                if not reset_name.strip() or not recovery_code or not reset_pass or not reset_confirm:
                    st.error("Please complete all fields.")

                elif reset_pass != reset_confirm:
                    st.error("The two passwords do not match.")

                else:
                    ok, result = reset_password(
                        conn, reset_name, recovery_code, reset_pass
                    )

                    if ok:
                        st.success("Password reset successfully.")
                        st.warning("Save your new recovery code somewhere safe.")
                        st.code(result)
                    else:
                        st.error(result)

conn.close()