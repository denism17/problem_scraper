"""
settings.py — Single source of truth for all scraper configuration.

Centralizes the target app ID, per-star review counts, language,
country, and sort order so no magic values are scattered across files.
"""

from google_play_scraper import Sort


# ── Target application ──────────────────────────────────────────────
APP_ID: str = "com.evernote"

# ── Review quotas per star rating ────────────────────────────────────
# Keys   = star rating (1-5)
# Values = number of newest reviews to fetch
REVIEW_QUOTAS: dict[int, int] = {
    1: 150,
    2: 200,
    3: 150,
}

# ── Locale / market settings ────────────────────────────────────────
LANGUAGE: str = "en"
COUNTRY: str = "us"

# ── Sort order (NEWEST first) ───────────────────────────────────────
SORT_ORDER: Sort = Sort.NEWEST

# ── Output path ─────────────────────────────────────────────────────
OUTPUT_DIR: str = "data/raw"
OUTPUT_FILENAME: str = "evernote_reviews.json"

# ── Network resilience ──────────────────────────────────────────────
MAX_RETRIES: int = 3
RETRY_DELAY_SECONDS: float = 2.0
