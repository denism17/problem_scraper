"""
app.py — Streamlit dashboard entry point.

V2: Added time-series analysis, sub-issue drilldown, and
AI-powered Ideator with Ground Truth fact-checking.

Usage:
    streamlit run app.py
"""

import streamlit as st
from openai import OpenAI

from src.ai.prompts import build_ideator_prompt
from src.config.settings import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from src.dashboard.charts import (
    render_category_chart,
    render_sub_issue_pie,
    render_timeline_chart,
)
from src.dashboard.data_loader import load_analysis_data
from src.dashboard.details import render_details
from src.dashboard.filters import render_sidebar_filters


# ── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Review Analyzer — V2",
    page_icon="🐘",
    layout="wide",
)

# ── Header ──────────────────────────────────────────────────────────
st.title("🐘 Review Analyzer V2")
st.caption(
    "AI-powered analysis of Google Play reviews with timeline analysis, "
    "sub-issue drilldowns, and indie hacker market research."
)

st.divider()

# ── Load data ───────────────────────────────────────────────────────
try:
    df = load_analysis_data()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

# ── Sidebar filters + Ground Truth ─────────────────────────────────
filtered_df, ground_truth = render_sidebar_filters(df)

# ── KPI row ─────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Classified", len(df))
with col2:
    st.metric("Currently Shown", len(filtered_df))
with col3:
    unique_issues = filtered_df["specific_issue"].nunique()
    st.metric("Unique Issue Tags", unique_issues)
with col4:
    price_mentions = filtered_df[
        filtered_df["price_mentioned"] != "None"
    ].shape[0]
    st.metric("Price Mentions", price_mentions)

st.divider()

# ── Category bar chart ──────────────────────────────────────────────
render_category_chart(filtered_df)

st.divider()

# ── Time-series chart ───────────────────────────────────────────────
render_timeline_chart(filtered_df)

st.divider()

# ── Sub-issue drilldown ─────────────────────────────────────────────
render_sub_issue_pie(filtered_df)

st.divider()

# ── Detail view ─────────────────────────────────────────────────────
render_details(filtered_df)

st.divider()

# ── AI Ideator with Ground Truth Fact-Checking ─────────────────────
st.subheader("🧠 AI Ideator — Market Gap Finder")
st.caption(
    "Uses your Ground Truth to fact-check user complaints and surface "
    "real product opportunities for indie hackers."
)

if st.button("🚀 Run Ideator Analysis", type="primary", use_container_width=True):
    if not ground_truth.strip():
        st.warning("Please fill in the Ground Truth in the sidebar first.")
    else:
        # Build complaint summary for the ideator
        summary_lines = []
        for category in filtered_df["category"].unique():
            subset = filtered_df[filtered_df["category"] == category]
            top_issues = subset["specific_issue"].value_counts().head(5)
            summary_lines.append(f"\n### {category} ({len(subset)} complaints)")
            for issue, count in top_issues.items():
                summary_lines.append(f"  - {issue}: {count} mentions")

        complaint_summary = "\n".join(summary_lines)

        system_prompt = build_ideator_prompt(ground_truth)
        user_message = (
            f"Here is the complaint data from the app's Google Play reviews:\n"
            f"{complaint_summary}"
        )

        with st.spinner("🧠 AI is analyzing complaints vs. reality…"):
            try:
                client = OpenAI(base_url=LLM_BASE_URL, api_key=LLM_API_KEY)
                response = client.chat.completions.create(
                    model=LLM_MODEL,
                    temperature=0.3,
                    timeout=180,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message},
                    ],
                )
                ideator_output = response.choices[0].message.content
                st.markdown(ideator_output)
            except Exception as exc:
                st.error(f"Ideator failed: {exc}")
