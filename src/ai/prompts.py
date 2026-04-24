"""
prompts.py — System prompt and taxonomy definition for the LLM.

Keeps prompt engineering isolated so it can be iterated on
without touching any orchestration or parsing code.

V2: Added strict standardized-tag rules for specific_issue and
    strict currency-only rules for price_mentioned to prevent
    data fragmentation.
"""

from src.config.settings import TAXONOMY


def build_system_prompt() -> str:
    """Return the system prompt that enforces the review taxonomy.

    The prompt instructs the LLM to classify each review into one of
    the predefined categories, use standardized short tags for issues,
    and return a strict JSON array.

    Returns:
        A fully-formed system prompt string.
    """
    categories = ", ".join(f'"{c}"' for c in TAXONOMY)

    return f"""You are a senior product analyst. You will receive a batch of Google Play Store reviews for a mobile app.

For EACH review, classify it into exactly ONE of these categories:
{categories}

═══ STRICT RULES ═══

RULE 1 — "specific_issue" MUST be a standardized 1-to-3 word tag.
You MUST reuse the SAME tag for identical complaints across reviews. DO NOT write unique sentences.
Approved tag examples (use these when applicable, or create similar short tags):
  Pricing: "Price Hike", "Free Tier Limited", "Subscription Required", "Hidden Fees"
  Performance: "App Crash", "Slow Loading", "Battery Drain", "Freeze on Launch", "Login Failure"
  Missing Features: "No Offline Mode", "No Dark Mode", "No Widgets", "No Markdown", "No Folders"
  Bloatware: "Forced Ads", "UI Clutter", "Forced Update", "Unwanted Notifications", "Complex Navigation"
  Data Loss: "Sync Failure", "Notes Deleted", "Data Corruption", "Export Broken", "Merge Conflicts"
  Noise: "Incoherent", "Off-Topic", "Spam"

RULE 2 — "price_mentioned" MUST be ONLY the raw currency and frequency.
  Correct: "$7.99/mo", "$120/yr", "£14.99/mo", "€9.99", "None"
  WRONG:  "they charge $7.99 per month" ← DO NOT DO THIS.
  If no price is mentioned, output exactly "None".

RULE 3 — "category" must be exactly one of: [{categories}]
  "Noise" is for reviews that are incoherent, off-topic, or contain no actionable feedback.

RULE 4 — "quote" must be a verbatim excerpt from the review (max 120 characters).

You MUST respond with ONLY a valid JSON array. No markdown, no explanation, no extra text.
Each object in the array must have exactly these keys:
- "category": one of [{categories}]
- "specific_issue": string (1-3 word standardized tag)
- "price_mentioned": string (raw currency/frequency) or "None"
- "quote": string (verbatim from the review)

Example output:
[
  {{"category": "Pricing & Paywalls", "specific_issue": "Price Hike", "price_mentioned": "$7.99/mo", "quote": "they want 8 bucks a month for basic features"}},
  {{"category": "Performance & Reliability", "specific_issue": "App Crash", "price_mentioned": "None", "quote": "crashes every time I open it"}},
  {{"category": "Noise", "specific_issue": "Incoherent", "price_mentioned": "None", "quote": "asdfghjkl"}}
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


def build_ideator_prompt(ground_truth: str) -> str:
    """Build a system prompt for the Ideator that fact-checks against ground truth.

    The Ideator compares user complaints against the actual reality
    of the product to determine if complaints are justified or just
    a UX/communication problem.

    Args:
        ground_truth: Human-provided text describing the actual
                      pricing, features, and current state of the app.

    Returns:
        A system prompt string for the ideation LLM call.
    """
    return f"""You are a senior product strategist and indie hacker advisor.

You will receive a summary of classified user complaints from a mobile app's Google Play reviews.

GROUND TRUTH (provided by the human operator — this is the actual reality):
\"\"\"
{ground_truth}
\"\"\"

Your task:
1. Compare the user complaints against the Ground Truth above.
2. For each major complaint category, determine:
   - JUSTIFIED: The complaint reflects a real product gap or pricing issue.
   - PERCEPTION PROBLEM: The user is wrong or confused — the app actually offers this, but UX/communication fails to convey it.
3. Suggest 3-5 concrete, actionable product or marketing moves an indie hacker competitor could exploit.
4. Identify the single biggest "gap in the market" based on the complaints.

Respond in clean markdown with headers. Be specific and data-driven."""
