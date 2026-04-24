"""
batch_processor.py — Splits reviews into LLM-sized batches.

Keeps batch logic separate so the batch size can be tuned
independently from the LLM call and parsing logic.
"""

from src.config.settings import BATCH_SIZE
from src.utils.logger import get_logger

logger = get_logger()


def create_batches(reviews: list[dict], batch_size: int = BATCH_SIZE) -> list[list[dict]]:
    """Split a flat list of reviews into equally-sized batches.

    Args:
        reviews:    Full list of review dicts.
        batch_size: Maximum reviews per batch.

    Returns:
        A list of review-dict lists, each at most ``batch_size`` long.
    """
    batches = [
        reviews[i : i + batch_size]
        for i in range(0, len(reviews), batch_size)
    ]
    logger.info(
        "Created %d batches of ≤%d reviews from %d total.",
        len(batches), batch_size, len(reviews),
    )
    return batches
