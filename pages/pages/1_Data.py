"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# exercise: keep only rows whose chosen number column is inside a range
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]
if number_columns:
    range_column = st.selectbox("Filter by number column", number_columns)
    column_values = df[range_column].dropna()
    if not column_values.empty and column_values.min() < column_values.max():
        low, high = float(column_values.min()), float(column_values.max())
        chosen = st.slider(f"{range_column} range", low, high, (low, high))
        df = df[df[range_column].between(*chosen)]

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()