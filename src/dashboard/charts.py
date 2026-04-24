"""
charts.py — Chart rendering for the Streamlit dashboard.

V2: Added time-series complaint volume chart and per-category
pie chart drilldown for sub-issue analysis.
"""

import pandas as pd
import streamlit as st


def render_category_chart(df: pd.DataFrame) -> None:
    """Render a horizontal bar chart of complaint counts per category.

    Args:
        df: Filtered analysis DataFrame with a ``category`` column.
    """
    if df.empty:
        st.info("No data to chart for the selected filters.")
        return

    st.subheader("📊 Complaints by Category")

    counts = (
        df["category"]
        .value_counts()
        .sort_values(ascending=True)
        .rename("count")
    )

    st.bar_chart(counts, horizontal=True, color="#FF6B6B")


def render_timeline_chart(df: pd.DataFrame) -> None:
    """Render a line chart of complaint volume over time.

    Groups complaints by week using the ``at`` timestamp field
    to show if complaint spikes correlate with specific dates.

    Args:
        df: Filtered analysis DataFrame with an ``at`` column.
    """
    if df.empty or "at" not in df.columns:
        st.info("No timeline data available.")
        return

    st.subheader("📈 Complaint Volume Over Time")

    timeline_df = df.copy()
    timeline_df["at"] = pd.to_datetime(timeline_df["at"], errors="coerce")
    timeline_df = timeline_df.dropna(subset=["at"])

    if timeline_df.empty:
        st.info("No valid timestamps in the data.")
        return

    # Group by week for a cleaner line
    weekly = (
        timeline_df
        .set_index("at")
        .resample("W")
        .size()
        .rename("complaints")
        .to_frame()
    )

    st.line_chart(weekly, y="complaints", color="#4ECDC4")

    # Show the date range
    st.caption(
        f"Date range: {timeline_df['at'].min().strftime('%Y-%m-%d')} → "
        f"{timeline_df['at'].max().strftime('%Y-%m-%d')}"
    )


def render_sub_issue_pie(df: pd.DataFrame) -> None:
    """Render a pie chart of sub-issue tag breakdown for a selected category.

    Lets the user pick a category and see which standardized
    ``specific_issue`` tags dominate within it.

    Args:
        df: Filtered analysis DataFrame.
    """
    if df.empty:
        return

    st.subheader("🔬 Sub-Issue Drilldown")

    categories = sorted(df["category"].unique().tolist()),
    selected_category = st.selectbox(
        "Select a category to drill into:",
        options=sorted(df["category"].unique().tolist()),
        key="pie_category_select",
    )

    subset = df[df["category"] == selected_category]

    if subset.empty:
        st.info(f"No reviews in '{selected_category}'.")
        return

    issue_counts = (
        subset["specific_issue"]
        .value_counts()
        .head(10)  # Top 10 sub-issues for readability
    )

    # Streamlit doesn't have a native pie chart — use a
    # horizontal bar as a clean alternative that shows proportions
    st.caption(f"Top issue tags within **{selected_category}**:")

    chart_data = issue_counts.rename("count").to_frame()
    st.bar_chart(chart_data, horizontal=True, color="#FFE66D")

    # Also show as a clean metric summary
    total = len(subset)
    top_issue = issue_counts.index[0]
    top_pct = round(issue_counts.iloc[0] / total * 100, 1)

    st.metric(
        label=f"Top issue in {selected_category}",
        value=top_issue,
        delta=f"{top_pct}% of category",
    )
