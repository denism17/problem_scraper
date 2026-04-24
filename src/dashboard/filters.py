"""
filters.py — Sidebar filter logic for the Streamlit dashboard.

V2: Added Ground Truth text area for the Ideator fact-checker,
and app selector for multi-app Competitor Clash Mode.
"""

import pandas as pd
import streamlit as st

from src.config.settings import TAXONOMY


def render_sidebar_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Render sidebar filters and return filtered data + ground truth.

    Displays:
    - App filter (if multi-app data is present).
    - Category multiselect.
    - Ground Truth text area for the Ideator.

    Args:
        df: Full analysis DataFrame.

    Returns:
        Tuple of (filtered DataFrame, ground truth string).
    """
    # ── App filter (Competitor Clash Mode) ──────────────────────────
    if "app_label" in df.columns and df["app_label"].nunique() > 1:
        st.sidebar.header("🆚 Competitor Clash")
        app_options = df["app_label"].unique().tolist()
        selected_apps = st.sidebar.multiselect(
            label="Select apps to compare:",
            options=app_options,
            default=app_options,
        )
        if selected_apps:
            df = df[df["app_label"].isin(selected_apps)]

    # ── Category filter ─────────────────────────────────────────────
    st.sidebar.header("🔍 Filter by Category")

    # Exclude "Noise" from default selection for cleaner initial view
    available = [c for c in TAXONOMY if c in df["category"].unique()]
    default = [c for c in available if c != "Noise"]

    selected = st.sidebar.multiselect(
        label="Select categories to display:",
        options=available,
        default=default,
    )

    if not selected:
        st.sidebar.warning("No categories selected — showing all.")
        filtered = df
    else:
        filtered = df[df["category"].isin(selected)]

    st.sidebar.metric("Reviews shown", len(filtered))

    # ── Ground Truth / Reality Check ────────────────────────────────
    st.sidebar.divider()
    st.sidebar.header("🔎 Ground Truth / Actual Pricing")

    ground_truth = st.sidebar.text_area(
        label="Describe the current reality of the app:",
        value=(
            "Current price: $14.99/mo or $130/yr for Personal plan. "
            "Free tier allows 50 notes and 1 notebook. "
            "Dark mode is available. Offline mode requires paid plan."
        ),
        height=150,
        help="Enter the actual pricing, features, and current state. "
             "The AI Ideator will compare complaints against this.",
    )

    return filtered, ground_truth
