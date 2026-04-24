"""
prompts.py — System prompt and taxonomy definition for the LLM.

Keeps prompt engineering isolated so it can be iterated on
without touching any orchestration or parsing code.
"""

from src.config.settings import TAXONOMY


def build_system_prompt() -> str:
    """Return the system prompt that enforces the review taxonomy.

    The prompt instructs the LLM to classify each review into one of
    the predefined categories and return a strict JSON array.

    Returns:
        A fully-formed system prompt string.
    """
    categories = ", ".join(f'"{c}"' for c in TAXONOMY)

    return f"""You are a senior product analyst. You will receive a batch of Google Play Store reviews for the Evernote app.

For EACH review, classify it into exactly ONE of these categories:
{categories}

Rules:
- "Noise" is for reviews that are incoherent, off-topic, or contain no actionable feedback.
- Extract a short, specific issue description (e.g., "App crashes after login").
- If the user mentions a price or cost, extract it into "price_mentioned". Otherwise set it to "None".
- "quote" must be a verbatim excerpt from the review (max 120 characters).

You MUST respond with ONLY a valid JSON array. No markdown, no explanation, no extra text.
Each object in the array must have exactly these keys:
- "category": one of [{categories}]
- "specific_issue": string
- "price_mentioned": string or "None"
- "quote": string (verbatim from the review)

Example output format:
[
  {{"category": "Pricing & Paywalls", "specific_issue": "Free tier too limited", "price_mentioned": "$7.99/month", "quote": "they want 8 bucks a month for basic features"}},
  {{"category": "Noise", "specific_issue": "Incoherent review", "price_mentioned": "None", "quote": "asdfghjkl"}}
]"""


def build_user_prompt(reviews: list[dict]) -> str:
    """Format a batch of reviews into a numbered user prompt.

    Args:
        reviews: List of review dicts with ``content``, ``score``, ``at``.

    Returns:
        A numbered list of reviews ready to send to the LLM.
    """
    lines = []
    for i, r in enumerate(reviews, 1):
        lines.append(
            f'{i}. [Score: {r["score"]}★] "{r["content"]}"'
        )
    return "Classify these reviews:\n\n" + "\n".join(lines)
