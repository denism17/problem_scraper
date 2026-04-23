"""
logger.py — Centralized logging configuration.

Provides a pre-configured logger instance that every module imports,
ensuring consistent log formatting and level across the project.
"""

import logging
import sys


def get_logger(name: str = "play_scraper") -> logging.Logger:
    """Return a shared logger with a consistent format.

    Args:
        name: Logger namespace (default: ``play_scraper``).

    Returns:
        A ``logging.Logger`` configured for console output.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)

        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
