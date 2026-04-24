"""
app.py — Streamlit dashboard entry point.

Usage:
    streamlit run app.py

Assembles the dashboard from modular components:
sidebar filters → bar chart → detail expanders.
"""

import streamlit as st

from src.dashboard.charts import render_category_chart
from src.dashboard.data_loader import load_analysis_data
from src.dashboard.details import render_details
from src.dashboard.filters import render_sidebar_filters


# ── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Evernote Review Analyzer",
    page_icon="🐘",
    layout="wide",
)

# ── Header ──────────────────────────────────────────────────────────
st.title("🐘 Evernote Review Analyzer")
st.caption(
    "AI-powered analysis of 500 mixed/negative Google Play reviews "
    "classified into actionable product categories."
)

st.divider()

# ── Load data ───────────────────────────────────────────────────────
try:
    df = load_analysis_data()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

# ── Sidebar filters ────────────────────────────────────────────────
filtered_df = render_sidebar_filters(df)

# ── KPI row ─────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Classified", len(df))
with col2:
    st.metric("Currently Shown", len(filtered_df))
with col3:
    unique_issues = filtered_df["specific_issue"].nunique()
    st.metric("Unique Issues", unique_issues)

st.divider()

# ── Chart ───────────────────────────────────────────────────────────
render_category_chart(filtered_df)

st.divider()

# ── Detail view ─────────────────────────────────────────────────────
render_details(filtered_df)
