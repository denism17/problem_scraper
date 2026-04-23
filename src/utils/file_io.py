"""
file_io.py — Filesystem utilities for directory creation and JSON export.

Keeps all I/O side-effects in one place so the rest of the codebase
stays pure and testable.
"""

import json
import os

from src.utils.logger import get_logger

logger = get_logger()


def ensure_directory(path: str) -> None:
    """Create a directory (and parents) if it does not exist.

    Args:
        path: Directory path to create.
    """
    os.makedirs(path, exist_ok=True)
    logger.info("Directory ready: %s", path)


def save_json(data: list[dict], filepath: str) -> None:
    """Write a list of dictionaries to a JSON file.

    Args:
        data:     List of review dicts to persist.
        filepath: Full path (including filename) for the output file.

    Raises:
        IOError: If the file cannot be written.
    """
    try:
        dir_name = os.path.dirname(filepath)
        if dir_name:
            ensure_directory(dir_name)

        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

        logger.info("Saved %d records → %s", len(data), filepath)
    except IOError as exc:
        logger.error("Failed to write %s: %s", filepath, exc)
        raise
