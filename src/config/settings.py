"""
settings.py — Single source of truth for all project configuration.

Centralizes target apps, per-star review counts, language,
country, sort order, LLM settings, and dashboard config so no
magic values are scattered across files.

V2: APP_ID → TARGET_APPS (list) for Competitor Clash Mode.
"""

from google_play_scraper import Sort


# ── Target applications (V2: multi-app support) ────────────────────
# Each entry: {"id": package_name, "label": human-readable name}
TARGET_APPS: list[dict[str, str]] = [
    {"id": "com.evernote", "label": "Evernote"},
    # {"id": "notion.id",  "label": "Notion"},    # ← uncomment to add
]

# Legacy alias — kept for backward compatibility with scraper modules
APP_ID: str = TARGET_APPS[0]["id"]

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

# ── LLM / Ollama settings ───────────────────────────────────────────
LLM_BASE_URL: str = "http://localhost:11434/v1"
LLM_API_KEY: str = "ollama"
LLM_MODEL: str = "llama3.1"
LLM_TEMPERATURE: float = 0.1          # Low temp → deterministic output
LLM_TIMEOUT_SECONDS: int = 120        # Per-batch timeout

# ── Processed data output ───────────────────────────────────────────
PROCESSED_DIR: str = "data/processed"
PROCESSED_FILENAME: str = "ai_analysis.json"

# ── Taxonomy categories ─────────────────────────────────────────────
TAXONOMY: list[str] = [
    "Pricing & Paywalls",
    "Performance & Reliability",
    "Missing Features",
    "Bloatware & Bad UX",
    "Data Loss & Syncing",
    "Noise",
]

# ── Batch processing ────────────────────────────────────────────────
BATCH_SIZE: int = 25   # Reviews per LLM call (fits context window)
