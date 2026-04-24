"""
filters.py — Sidebar filter logic for the Streamlit dashboard.

Builds the multiselect widget and applies the filter to the DataFrame.
"""

import pandas as pd
import streamlit as st

from src.config.settings import TAXONOMY


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render category filters in the sidebar and return filtered data.

    Displays a multiselect with all taxonomy categories pre-selected.
    The user can deselect categories to hide them from the dashboard.

    Args:
        df: Full analysis DataFrame.

    Returns:
        Filtered DataFrame containing only the selected categories.
    """
    st.sidebar.header("🔍 Filter by Category")

    # Exclude "Noise" from default selection for cleaner initial view
    default = [c for c in TAXONOMY if c != "Noise"]

    selected = st.sidebar.multiselect(
        label="Select categories to display:",
        options=TAXONOMY,
        default=default,
    )

    if not selected:
        st.sidebar.warning("No categories selected — showing all.")
        return df

    filtered = df[df["category"].isin(selected)]

    st.sidebar.metric("Reviews shown", len(filtered))

    return filtered
