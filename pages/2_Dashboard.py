"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import sqlite3

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()


@st.cache_data(ttl="30s")
def load_dashboard_data():
    """Read the records for the dashboard and close its database connection."""
    conn = connect_database()
    try:
        return get_all_records(conn)
    finally:
        conn.close()


st.title("Dashboard")
try:
    df = load_dashboard_data()
except sqlite3.OperationalError:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [column for column in df.select_dtypes("number").columns if column != "row_id"]
if not text_columns or not number_columns:
    st.info("The dashboard needs at least one text column and one numeric column.")
    st.stop()

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# Filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# Headline numbers
left, middle, right = st.columns(3)
left.metric("Rows", len(df))
middle.metric(f"Average {value}", round(df[value].mean(), 2))
right.metric(f"Highest {value}", df[value].max())

# Charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(
    df[category].value_counts(),
    alt=f"Number of matching rows for each {category}",
)
right.subheader(f"Average {value} per {category}")
right.bar_chart(
    df.groupby(category)[value].mean(),
    alt=f"Average {value} for each {category}",
)

st.subheader(f"Every row: {value}")
st.line_chart(
    df[value].reset_index(drop=True),
    alt=f"{value} for the rows matching the selected filters",
)
