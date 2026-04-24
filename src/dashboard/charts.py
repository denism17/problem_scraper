"""
charts.py — Bar chart rendering for the Streamlit dashboard.

Uses Streamlit's native bar_chart for a clean, dependency-free
visualization of complaint counts per category.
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
