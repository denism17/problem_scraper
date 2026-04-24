"""
analyzer.py — Orchestrates the LLM analysis pipeline.

Wires together: load reviews → batch → prompt → LLM call → parse →
merge → save.  Each step delegates to a single-purpose module.
"""

import json
import os

from openai import OpenAI

from src.ai.batch_processor import create_batches
from src.ai.prompts import build_system_prompt, build_user_prompt
from src.ai.response_parser import parse_llm_response
from src.config.settings import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_TIMEOUT_SECONDS,
    OUTPUT_DIR,
    OUTPUT_FILENAME,
    PROCESSED_DIR,
    PROCESSED_FILENAME,
)
from src.utils.file_io import save_json
from src.utils.logger import get_logger

logger = get_logger()


def _get_client() -> OpenAI:
    """Create an OpenAI client pointed at the local Ollama endpoint.

    Returns:
        A configured ``OpenAI`` client instance.
    """
    return OpenAI(
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
    )


def _call_llm(client: OpenAI, system_prompt: str, user_prompt: str) -> str:
    """Send a single chat completion request to the LLM.

    Args:
        client:        Configured OpenAI client.
        system_prompt: The system message with taxonomy instructions.
        user_prompt:   The user message with numbered reviews.

    Returns:
        The raw text content of the LLM response.

    Raises:
        RuntimeError: On timeout or any API error.
    """
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            timeout=LLM_TIMEOUT_SECONDS,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content

    except Exception as exc:
        logger.error("LLM call failed: %s", exc)
        raise RuntimeError(f"LLM request failed: {exc}") from exc


def run_analysis() -> list[dict]:
    """Execute the full LLM analysis pipeline.

    Steps:
        1. Load raw reviews from ``data/raw/``.
        2. Split into batches.
        3. For each batch: build prompt → call LLM → parse response.
        4. Merge all results and save to ``data/processed/``.

    Returns:
        The full list of classified review dicts.
    """
    # Step 1 — Load raw reviews
    raw_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
    logger.info("Loading reviews from %s", raw_path)

    with open(raw_path, "r", encoding="utf-8") as fh:
        reviews = json.load(fh)

    logger.info("Loaded %d reviews.", len(reviews))

    # Step 2 — Batch
    batches = create_batches(reviews)

    # Step 3 — Process each batch
    client = _get_client()
    system_prompt = build_system_prompt()
    all_results: list[dict] = []

    for idx, batch in enumerate(batches, 1):
        logger.info("Processing batch %d/%d (%d reviews)…", idx, len(batches), len(batch))

        user_prompt = build_user_prompt(batch)

        try:
            raw_response = _call_llm(client, system_prompt, user_prompt)
            parsed = parse_llm_response(raw_response)
            all_results.extend(parsed)
            logger.info(
                "Batch %d → %d classified entries.", idx, len(parsed),
            )
        except (ValueError, RuntimeError) as exc:
            logger.error("Batch %d failed: %s — skipping.", idx, exc)
            continue

    # Step 4 — Save
    output_path = os.path.join(PROCESSED_DIR, PROCESSED_FILENAME)
    save_json(all_results, output_path)

    logger.info("Analysis complete — %d total entries saved.", len(all_results))
    return all_results
