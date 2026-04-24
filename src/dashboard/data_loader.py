"""
data_loader.py — Reads the processed AI analysis JSON into a DataFrame.

Single responsibility: file → DataFrame, nothing else.
"""

import json
import os

import pandas as pd

from src.config.settings import PROCESSED_DIR, PROCESSED_FILENAME
from src.utils.logger import get_logger

logger = get_logger()


def load_analysis_data() -> pd.DataFrame:
    """Load the AI analysis results as a pandas DataFrame.

    Returns:
        DataFrame with columns: category, specific_issue,
        price_mentioned, quote.

    Raises:
        FileNotFoundError: If ai_analysis.json does not exist yet.
    """
    filepath = os.path.join(PROCESSED_DIR, PROCESSED_FILENAME)

    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Analysis file not found: {filepath}. "
            "Run 'python3 analyze.py' first."
        )

    with open(filepath, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    df = pd.DataFrame(data)
    logger.info("Loaded %d analysis entries from %s", len(df), filepath)
    return df
