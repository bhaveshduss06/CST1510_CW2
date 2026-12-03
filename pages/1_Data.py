"""Display, search, filter and sort the database records."""

import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    count_records, get_all_records,
    get_columns, search_records
)
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")

# Protect the page from users who are not logged in
require_login()

st.title("Data Explorer")
st.write("Search, filter and explore the available records.")

conn = connect_database()

# Load records from the database
try:
    df = get_all_records(conn)
except Exception:
    conn.close()
    st.info("No data available. Run python load_data.py first.")
    st.stop()

total_records = count_records(conn)

# Search for specific records
st.subheader("Search records")

left, right = st.columns([1, 2])

search_column = left.selectbox(
    "Search in column", get_columns(conn)
)

search_text = right.text_input("Contains")

if search_text.strip():
    df = search_records(conn, search_column, search_text.strip())

# Filter records using a numerical column
st.subheader("Filter records")

number_columns = df.select_dtypes("number").columns.tolist()

if number_columns and not df.empty:
    filter_column = st.selectbox("Filter by", number_columns)

    if df[filter_column].count() > 0:
        minimum = float(df[filter_column].min())
        maximum = float(df[filter_column].max())

        if minimum < maximum:
            selected_value = st.slider(
                "Minimum value", minimum, maximum, minimum
            )

            df = df[df[filter_column] >= selected_value]

# Sort the records
st.subheader("Sort records")

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)

df = df.sort_values(
    sort_column, ascending=not largest_first
)

# Display the results
st.subheader("Results")

st.metric("Total records", total_records)
st.caption(f"Showing {len(df)} of {total_records} rows")

if df.empty:
    st.warning("No matching records found.")
else:
    st.dataframe(df, hide_index=True)

conn.close()