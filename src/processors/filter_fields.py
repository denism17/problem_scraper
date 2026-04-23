"""
filter_fields.py — Extracts only the required fields from raw reviews.

Keeps the data minimal: ``content``, ``score``, and ``at``.
"""

from src.utils.logger import get_logger

logger = get_logger()

FIELDS_TO_KEEP: list[str] = ["content", "score", "at"]


def filter_fields(raw_reviews: list[dict]) -> list[dict]:
    """Strip each review dict down to the three required fields.

    Args:
        raw_reviews: List of full review dicts from the scraper.

    Returns:
        List of dicts containing only ``content``, ``score``, ``at``.
    """
    filtered = [
        {field: review.get(field) for field in FIELDS_TO_KEEP}
        for review in raw_reviews
    ]
    logger.info(
        "Filtered %d reviews → kept fields: %s",
        len(filtered), FIELDS_TO_KEEP,
    )
    return filtered
