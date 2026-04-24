"""
main.py — Orchestrator for the Google Play review scraper.

V2: Loops through TARGET_APPS to scrape multiple apps and tags
each review with an ``app_id`` and ``app_label`` field for
side-by-side competitor comparison in the dashboard.

Runs the full pipeline per app:
  1. Fetch reviews per star rating.
  2. Filter to required fields only.
  3. Format datetime → ISO 8601.
  4. Tag with app identity.
  5. Merge all batches into one dataset.
  6. Save to JSON.
"""

import os
import sys

from src.config.settings import OUTPUT_DIR, REVIEW_QUOTAS, TARGET_APPS
from src.processors.filter_fields import filter_fields
from src.processors.format_dates import format_dates
from src.processors.merge_reviews import merge_reviews
from src.scraper.fetch_reviews import fetch_reviews_by_score
from src.utils.file_io import save_json
from src.utils.logger import get_logger

logger = get_logger()


def _tag_reviews(reviews: list[dict], app_id: str, app_label: str) -> list[dict]:
    """Add app_id and app_label fields to each review dict.

    Args:
        reviews:   List of review dicts.
        app_id:    Package name (e.g., ``com.evernote``).
        app_label: Human-readable app name (e.g., ``Evernote``).

    Returns:
        The same list with two new keys added to each dict.
    """
    for review in reviews:
        review["app_id"] = app_id
        review["app_label"] = app_label
    return reviews


def _scrape_single_app(app_id: str, app_label: str) -> list[dict]:
    """Run the fetch → filter → format → tag pipeline for one app.

    Args:
        app_id:    Google Play package name.
        app_label: Human-readable name for tagging.

    Returns:
        List of processed, tagged review dicts for this app.
    """
    logger.info("─" * 40)
    logger.info("Scraping: %s (%s)", app_label, app_id)
    logger.info("─" * 40)

    processed_batches: list[list[dict]] = []

    for star_rating, count in REVIEW_QUOTAS.items():
        # Step 1 — Fetch
        raw = fetch_reviews_by_score(score=star_rating, count=count, app_id=app_id)

        # Step 2 — Filter to content, score, at
        filtered = filter_fields(raw)

        # Step 3 — Datetime → ISO string
        formatted = format_dates(filtered)

        # Step 4 — Tag with app identity
        tagged = _tag_reviews(formatted, app_id, app_label)

        processed_batches.append(tagged)

    return merge_reviews(processed_batches)


def run_pipeline() -> None:
    """Execute the scraping pipeline for all target apps.

    Iterates through TARGET_APPS, scrapes each, merges all results
    into a single dataset, and saves to JSON.
    """
    logger.info("=" * 60)
    logger.info("Starting Google Play review scraper (V2 — multi-app)")
    logger.info("Target apps: %s", [a['label'] for a in TARGET_APPS])
    logger.info("Quotas per app: %s", REVIEW_QUOTAS)
    logger.info("=" * 60)

    all_reviews: list[dict] = []

    for app in TARGET_APPS:
        app_reviews = _scrape_single_app(app["id"], app["label"])
        all_reviews.extend(app_reviews)

    # Build a filename that reflects multi-app mode
    if len(TARGET_APPS) == 1:
        filename = f"{TARGET_APPS[0]['label'].lower()}_reviews.json"
    else:
        labels = "_vs_".join(a["label"].lower() for a in TARGET_APPS)
        filename = f"{labels}_reviews.json"

    output_path = os.path.join(OUTPUT_DIR, filename)
    save_json(all_reviews, output_path)

    logger.info("=" * 60)
    logger.info("Pipeline complete — %d total reviews saved → %s", len(all_reviews), output_path)
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as exc:
        logger.error("Pipeline failed: %s", exc)
        sys.exit(1)
