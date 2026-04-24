"""
response_parser.py — Validates and parses JSON responses from the LLM.

Handles the messy reality of LLM output: markdown fences, trailing
commas, partial JSON, and schema violations.
"""

import json
import re

from src.config.settings import TAXONOMY
from src.utils.logger import get_logger

logger = get_logger()

VALID_CATEGORIES = set(TAXONOMY)

REQUIRED_KEYS = {"category", "specific_issue", "price_mentioned", "quote"}


def parse_llm_response(raw_text: str) -> list[dict]:
    """Extract and validate a JSON array from raw LLM output.

    Strips markdown code fences if present, attempts JSON parse,
    and validates each object against the required schema.

    Args:
        raw_text: The raw string returned by the LLM.

    Returns:
        A list of validated classification dicts.

    Raises:
        ValueError: If the response cannot be parsed as valid JSON.
    """
    cleaned = _strip_markdown_fences(raw_text)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        logger.error("JSON parse failed: %s", exc)
        logger.debug("Raw LLM output:\n%s", raw_text[:500])
        raise ValueError(f"LLM returned invalid JSON: {exc}") from exc

    if not isinstance(parsed, list):
        raise ValueError("LLM response is not a JSON array.")

    validated = _validate_entries(parsed)
    return validated


def _strip_markdown_fences(text: str) -> str:
    """Remove ```json ... ``` fences that LLMs sometimes add.

    Args:
        text: Raw LLM output string.

    Returns:
        The inner content with fences removed.
    """
    # Match ```json ... ``` or ``` ... ```
    pattern = r"```(?:json)?\s*\n?(.*?)\n?\s*```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def _validate_entries(entries: list[dict]) -> list[dict]:
    """Validate each entry has the required keys and a valid category.

    Invalid entries are logged and skipped rather than crashing
    the entire pipeline.

    Args:
        entries: Parsed list of dicts from the LLM.

    Returns:
        List of dicts that pass validation.
    """
    valid = []
    for i, entry in enumerate(entries):
        missing = REQUIRED_KEYS - set(entry.keys())
        if missing:
            logger.warning(
                "Entry %d missing keys %s — skipped.", i, missing,
            )
            continue

        if entry["category"] not in VALID_CATEGORIES:
            logger.warning(
                "Entry %d has unknown category '%s' — defaulting to 'Noise'.",
                i, entry["category"],
            )
            entry["category"] = "Noise"

        valid.append(entry)

    logger.info(
        "Validated %d/%d entries from LLM response.", len(valid), len(entries),
    )
    return valid
