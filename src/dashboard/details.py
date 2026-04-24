"""
details.py — Expander layout for review quotes and issues.

Renders each category as a collapsible section with a clean
table of specific issues and verbatim quotes.
"""

import pandas as pd
import streamlit as st


# Category → emoji mapping for visual polish
_EMOJI_MAP: dict[str, str] = {
    "Pricing & Paywalls": "💰",
    "Performance & Reliability": "⚡",
    "Missing Features": "🧩",
    "Bloatware & Bad UX": "🗑️",
    "Data Loss & Syncing": "🔄",
    "Noise": "🔇",
}


def render_details(df: pd.DataFrame) -> None:
    """Render expandable detail sections grouped by category.

    Each category gets its own expander containing a table of
    specific issues, prices mentioned, and verbatim quotes.

    Args:
        df: Filtered analysis DataFrame.
    """
    if df.empty:
        st.info("No reviews to display for the selected filters.")
        return

    st.subheader("📝 Review Details")

    categories = df["category"].value_counts().index.tolist()

    for category in categories:
        subset = df[df["category"] == category]
        emoji = _EMOJI_MAP.get(category, "📌")
        label = f"{emoji} {category} ({len(subset)} reviews)"

        with st.expander(label, expanded=False):
            display_df = subset[
                ["specific_issue", "price_mentioned", "quote"]
            ].reset_index(drop=True)

            display_df.columns = ["Issue", "Price Mentioned", "Quote"]
            display_df.index += 1  # 1-based index for readability

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=False,
            )
