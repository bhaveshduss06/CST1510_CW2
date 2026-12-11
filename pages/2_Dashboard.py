"""
Week 11: Dashboard showing numbers and charts about the data.
"""

# Question: Which continent has the highest average number of COVID-19 cases?

import streamlit as st
import plotly.express as px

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

# Display summary statistics in cards
c1, c2, c3 = st.columns(3)

c1.metric(
    "Total Records",
    f"{len(df):,}",
    border=True
)

c2.metric(
    f"Average {value.capitalize()}",
    f"{df[value].mean():,.2f}",
    border=True
)

c3.metric(
    f"Highest {value.capitalize()}",
    f"{df[value].max():,.0f}",
    border=True
)

# Display an interactive world map
st.subheader("Global COVID-19 Statistics")
st.caption("Hover over a country to explore its statistics.")

fig = px.choropleth(
    df,
    locations="country",
    locationmode="country names",
    color=value,
    hover_name="country",
    color_continuous_scale="Plasma",
    projection="natural earth",
    template="plotly_dark"
)

# Improve the appearance of the map
fig.update_geos(
    showframe=False,
    showcoastlines=False,
    showcountries=True,
    countrycolor="#475569",
    showland=True,
    landcolor="#243B64",
    showocean=True,
    oceancolor="rgba(0,0,0,0)",
    bgcolor="rgba(0,0,0,0)"
)


# Adjust the map size and layout
fig.update_layout(
    height=550,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=20, b=0),
    coloraxis_colorbar=dict(
        title=value.capitalize()
    )
)

st.plotly_chart(fig, use_container_width=True, theme=None)

# Display bar charts
# Display the top 10 categories
left, right = st.columns(2)

# Count the records in each category
row_counts = df[category].value_counts().head(10)

left.subheader(f"Top 10 {category} by record count")
left.bar_chart(
    row_counts,
    color="#A855F7",
    horizontal=True
)

# Calculate the highest average values
top_average = df.groupby(category)[value].mean()
top_average = top_average.sort_values(ascending=False).head(10)

right.subheader(f"Top 10 {category} by average {value}")
right.bar_chart(
    top_average,
    color="#22D3EE",
    horizontal=True
)

# Display the selected measurement across records
st.subheader(f"Distribution of {value.capitalize()}")

st.line_chart(
    df[value].reset_index(drop=True),
    color="#A855F7",
    height=300
)

st.caption("Each point represents a record, not a date.")

# Exercise: compare average cases by continent
st.subheader("Average COVID-19 cases by continent")

average_cases = df.groupby("continent")["cases"].mean()
average_cases = average_cases.dropna().sort_values(ascending=False)

if not average_cases.empty:
    st.bar_chart(
    average_cases,
    color="#8B5CF6",
    horizontal=True
)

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
st.subheader("Average COVID-19 deaths by continent")

average_deaths = df.groupby("continent")["deaths"].mean()
average_deaths = average_deaths.dropna().sort_values(ascending=False)

if not average_deaths.empty:
    st.bar_chart(
        average_deaths,
        color="#F472B6",
        horizontal=True
    )

    st.success(
        f"{average_deaths.idxmax()} has the highest average "
        f"number of deaths: {average_deaths.max():,.2f}"
    )
else:
    st.info("No death data is available for this selection.")