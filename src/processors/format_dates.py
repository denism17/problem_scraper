"""
format_dates.py — Converts datetime objects to ISO 8601 strings.

Ensures the ``at`` field is JSON-serializable and consistently
formatted across all reviews.
"""

from datetime import datetime

from src.utils.logger import get_logger

logger = get_logger()


def format_dates(reviews_list: list[dict]) -> list[dict]:
    """Convert the ``at`` timestamp in each review to an ISO 8601 string.

    If ``at`` is already a string or is missing, it is left as-is.

    Args:
        reviews_list: List of review dicts with an ``at`` field.

    Returns:
        The same list with ``at`` values converted to ISO strings.
    """
    formatted = []
    for review in reviews_list:
        entry = dict(review)  # shallow copy to avoid mutating original
        if isinstance(entry.get("at"), datetime):
            entry["at"] = entry["at"].isoformat()
        formatted.append(entry)

    logger.info("Formatted dates for %d reviews.", len(formatted))
    return formatted
