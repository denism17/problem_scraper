"""
analyze.py — CLI entry point for the LLM analysis pipeline.

Usage:
    python3 analyze.py

Reads data/raw/evernote_reviews.json, sends batches to the local
Ollama LLM, and writes data/processed/ai_analysis.json.
"""

import sys

from src.ai.analyzer import run_analysis
from src.utils.logger import get_logger

logger = get_logger()


if __name__ == "__main__":
    try:
        logger.info("=" * 60)
        logger.info("Starting LLM analysis pipeline")
        logger.info("=" * 60)
        results = run_analysis()
        logger.info("=" * 60)
        logger.info("Done — %d entries classified.", len(results))
        logger.info("=" * 60)
    except Exception as exc:
        logger.error("Analysis pipeline failed: %s", exc)
        sys.exit(1)
