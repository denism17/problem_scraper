"""
merge_reviews.py — Merges review batches from multiple star ratings.

Uses pandas to concatenate, deduplicate, and reset the index,
producing one clean DataFrame (or list of dicts) ready for export.
"""

import pandas as pd

from src.utils.logger import get_logger

logger = get_logger()


def merge_reviews(batches: list[list[dict]]) -> list[dict]:
    """Merge multiple review lists into a single deduplicated list.

    Args:
        batches: A list of review-dict lists (one per star rating).

    Returns:
        A single merged list of review dicts, sorted newest-first.
    """
    frames = [pd.DataFrame(batch) for batch in batches if batch]

    if not frames:
        logger.warning("No review batches to merge.")
        return []

    merged_df = pd.concat(frames, ignore_index=True)

    # Drop exact duplicates (same content + score + timestamp)
    before = len(merged_df)
    merged_df = merged_df.drop_duplicates(
        subset=["content", "score", "at"],
    ).reset_index(drop=True)
    after = len(merged_df)

    if before != after:
        logger.info("Removed %d duplicate reviews.", before - after)

    # Sort by date descending (newest first)
    merged_df = merged_df.sort_values(
        by="at", ascending=False,
    ).reset_index(drop=True)

    logger.info("Merged dataset: %d total reviews.", len(merged_df))
    return merged_df.to_dict(orient="records")
