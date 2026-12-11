"""Week 12: Chat with an AI about the dataset."""

import os
import streamlit as st

from app_model.ai import AI_PROVIDER, DataAssistant
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Find the API key from the environment or secrets file."""
    key = os.environ.get("AI_API_KEY")

    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

# Check if an API key is available
api_key = find_api_key()

if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com.\n"
        "2. Copy `.streamlit/secrets.toml.example` to "
        "`.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

# Load the records from the database
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

# Create a list to store the conversation
if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Display previous messages
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Allow the user to ask a question
question = st.chat_input("Ask a question about the data")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):
        assistant = DataAssistant(df, api_key)
        answer = assistant.ask(question, st.session_state["chat"])

    with st.chat_message("assistant"):
        st.write(answer)

    # Save the question and answer
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

# Allow the user to clear the conversation
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()