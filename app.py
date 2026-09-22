from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from config.settings import DATABASE_PATH, FAMILY_CONFIG
from src.storage import ModelStore

st.set_page_config(page_title="Open Model Intelligence Tracker", page_icon="🔎", layout="wide")
st.title("Open Model Intelligence Tracker")
st.caption("Discover official releases and community derivatives on the Hugging Face Hub.")

store = ModelStore(DATABASE_PATH)
store.initialize()

search = st.text_input("Search models or publishers", placeholder="e.g. Llama, Qwen, bartowski")
family = st.selectbox("Model family", ["All", *FAMILY_CONFIG])
official_filter = st.segmented_control(
    "Publisher type", ["All", "Official", "Community"], default="All"
)

where: list[str] = []
params: list[object] = []
if search:
    where.append("(model_id LIKE ? OR publisher LIKE ?)")
    term = f"%{search}%"
    params.extend([term, term])
if family != "All":
    where.append("family = ?")
    params.append(family)
if official_filter != "All":
    where.append("is_official = ?")
    params.append(official_filter == "Official")

query = "SELECT * FROM models"
if where:
    query += " WHERE " + " AND ".join(where)
query += " ORDER BY downloads DESC, model_id LIMIT 1000"

try:
    with store.connect() as connection:
        frame = pd.read_sql_query(query, connection, params=params)
except sqlite3.Error as exc:
    st.error(f"Could not read the model database: {exc}")
    st.stop()

if frame.empty:
    st.info("No models found. Run `python scripts/ingest_models.py` to populate the database.")
else:
    frame["publisher_type"] = frame["is_official"].map({1: "Official", 0: "Community"})
    frame["model"] = frame.apply(
        lambda row: f"https://huggingface.co/{row['model_id']}", axis=1
    )
    st.metric("Matching models", len(frame))
    st.dataframe(
        frame[["model_id", "publisher", "family", "publisher_type", "pipeline_tag", "downloads", "likes", "last_modified", "model"]],
        column_config={
            "model_id": "Model ID",
            "publisher": "Publisher",
            "family": "Family",
            "publisher_type": "Type",
            "pipeline_tag": "Task",
            "downloads": st.column_config.NumberColumn("Downloads", format="localized"),
            "likes": st.column_config.NumberColumn("Likes", format="localized"),
            "last_modified": "Last modified",
            "model": st.column_config.LinkColumn("Source", display_text="Open on Hugging Face"),
        },
        hide_index=True,
        use_container_width=True,
    )

