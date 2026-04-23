"""
fetch_reviews.py — Fetches raw reviews from the Google Play Store.

Handles network errors with exponential back-off retries.
Returns the raw list of review dicts exactly as the library provides them.
"""

import time

from google_play_scraper import Sort, reviews

from src.config.settings import (
    APP_ID,
    COUNTRY,
    LANGUAGE,
    MAX_RETRIES,
    RETRY_DELAY_SECONDS,
    SORT_ORDER,
)
from src.utils.logger import get_logger

logger = get_logger()


def fetch_reviews_by_score(
    score: int,
    count: int,
    app_id: str = APP_ID,
    sort: Sort = SORT_ORDER,
    lang: str = LANGUAGE,
    country: str = COUNTRY,
) -> list[dict]:
    """Fetch *count* reviews for a single star rating from Google Play.

    Uses continuation tokens internally to paginate until the requested
    number of reviews is collected or no more reviews are available.

    Args:
        score:   Star rating to filter (1-5).
        count:   Number of reviews to retrieve.
        app_id:  Google Play app identifier.
        sort:    Sort order (default: NEWEST).
        lang:    Language code.
        country: Country code.

    Returns:
        A list of raw review dictionaries.

    Raises:
        RuntimeError: If all retry attempts are exhausted.
    """
    collected: list[dict] = []
    continuation_token = None
    batch_size = min(count, 200)  # API max per request

    logger.info(
        "Fetching %d reviews for %d-star rating (app: %s)…",
        count, score, app_id,
    )

    while len(collected) < count:
        remaining = count - len(collected)
        fetch_count = min(remaining, batch_size)

        result, continuation_token = _fetch_with_retry(
            app_id=app_id,
            sort=sort,
            lang=lang,
            country=country,
            score=score,
            count=fetch_count,
            continuation_token=continuation_token,
        )

        if not result:
            logger.warning(
                "No more reviews available for %d-star. Got %d/%d.",
                score, len(collected), count,
            )
            break

        collected.extend(result)

        if continuation_token is None:
            break

    logger.info(
        "Collected %d reviews for %d-star rating.", len(collected), score,
    )
    return collected[:count]


def _fetch_with_retry(
    app_id: str,
    sort: Sort,
    lang: str,
    country: str,
    score: int,
    count: int,
    continuation_token,
) -> tuple[list[dict], object]:
    """Execute a single paginated fetch with retry logic.

    Args:
        app_id:             Google Play app identifier.
        sort:               Sort order.
        lang:               Language code.
        country:            Country code.
        score:              Star rating filter.
        count:              Number of reviews to request.
        continuation_token: Pagination token from a previous call.

    Returns:
        A tuple of (review_list, next_continuation_token).

    Raises:
        RuntimeError: After exhausting all retries.
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            result, token = reviews(
                app_id,
                lang=lang,
                country=country,
                sort=sort,
                count=count,
                filter_score_with=score,
                continuation_token=continuation_token,
            )
            return result, token

        except Exception as exc:
            delay = RETRY_DELAY_SECONDS * attempt
            logger.warning(
                "Attempt %d/%d failed for %d-star: %s — retrying in %.1fs",
                attempt, MAX_RETRIES, score, exc, delay,
            )
            time.sleep(delay)

    raise RuntimeError(
        f"All {MAX_RETRIES} attempts failed for {score}-star reviews."
    )
