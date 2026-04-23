"""
main.py — Orchestrator for the Google Play review scraper.

Runs the full pipeline:
  1. Fetch reviews per star rating (from settings).
  2. Filter to required fields only.
  3. Format datetime → ISO 8601.
  4. Merge all batches into one dataset.
  5. Save to JSON.
"""

import os
import sys

from src.config.settings import OUTPUT_DIR, OUTPUT_FILENAME, REVIEW_QUOTAS
from src.processors.filter_fields import filter_fields
from src.processors.format_dates import format_dates
from src.processors.merge_reviews import merge_reviews
from src.scraper.fetch_reviews import fetch_reviews_by_score
from src.utils.file_io import save_json
from src.utils.logger import get_logger

logger = get_logger()


def run_pipeline() -> None:
    """Execute the complete scraping pipeline end-to-end.

    Steps:
        1. Iterate over each (star_rating, count) pair in REVIEW_QUOTAS.
        2. Fetch raw reviews → filter fields → format dates.
        3. Merge all processed batches.
        4. Write the final dataset to JSON.
    """
    logger.info("=" * 60)
    logger.info("Starting Google Play review scraper")
    logger.info("Quotas: %s", REVIEW_QUOTAS)
    logger.info("=" * 60)

    processed_batches: list[list[dict]] = []

    for star_rating, count in REVIEW_QUOTAS.items():
        # Step 1 — Fetch
        raw = fetch_reviews_by_score(score=star_rating, count=count)

        # Step 2 — Filter to content, score, at
        filtered = filter_fields(raw)

        # Step 3 — Datetime → ISO string
        formatted = format_dates(filtered)

        processed_batches.append(formatted)

    # Step 4 — Merge all batches
    merged = merge_reviews(processed_batches)

    # Step 5 — Save
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
    save_json(merged, output_path)

    logger.info("=" * 60)
    logger.info("Pipeline complete — %d reviews saved.", len(merged))
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as exc:
        logger.error("Pipeline failed: %s", exc)
        sys.exit(1)
