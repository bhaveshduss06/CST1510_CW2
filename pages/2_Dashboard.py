"""
Week 11: Dashboard showing numbers and charts about the data.
"""

# Question: Which continent has the highest average number of COVID-19 cases?

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("COVID-19 Dashboard")
st.write("Explore and compare COVID-19 statistics.")

# Load records from the database
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run python load_data.py first.")
    st.stop()

# Separate text and numerical columns
text_columns = list(df.select_dtypes(exclude="number").columns)

number_columns = [
    c for c in df.select_dtypes("number").columns
    if c != "row_id"
]

# Choose the category and measurement
st.sidebar.subheader("Dashboard filters")

category = st.sidebar.selectbox(
    "Group by (text column)", text_columns
)

value = st.sidebar.selectbox(
    "Measure (number column)", number_columns
)

# Filter the selected categories
choices = sorted(df[category].dropna().unique())

chosen = st.sidebar.multiselect(
    f"Show these {category} values",
    choices,
    default=choices
)

df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# Display summary statistics
st.subheader("Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# Display bar charts
left, right = st.columns(2)

left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())

right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

# Display a line chart
st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

# Exercise: compare average cases by continent
st.subheader("Average COVID-19 cases by continent")

average_cases = df.groupby("continent")["cases"].mean()
average_cases = average_cases.dropna().sort_values(ascending=False)

if not average_cases.empty:
    st.bar_chart(average_cases)

    highest_continent = average_cases.idxmax()
    highest_average = average_cases.max()

    st.success(
        f"{highest_continent} has the highest average "
        f"number of cases among the filtered records: "
        f"{highest_average:,.2f}"
    )
else:
    st.info("No case data is available for this selection.")

# Compare average deaths across the selected continents
average_deaths = df.groupby("continent")["deaths"].mean()

st.subheader("Average COVID-19 deaths by continent")

st.bar_chart(average_deaths)

# Display the continent with the highest average
st.write("Highest average deaths:", average_deaths.idxmax())