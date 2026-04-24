feat(architecture): upgrade pipeline to V2 with anti-fragmentation, multi-app support, and advanced analytics

This commit transitions the application from a basic proof-of-concept (V1) to a production-grade market research pipeline (V2). It addresses the massive data fragmentation issue present in V1 and introduces advanced analytics, including time-series tracking and competitor benchmarking.

KEY UPGRADES FROM V1 TO V2:

1. AI Logic & Data Integrity (Anti-Fragmentation)
- V1 Issue: The LLM generated unique, sentence-long strings for every single review, resulting in 200+ un-groupable issues.
- V2 Fix: Updated `src/ai/prompts.py` with strict rules enforcing 1-to-3 word standardized tags (e.g., "Price Hike", "Sync Failure") and raw currency extraction for exact willingness-to-pay metrics.
- Added `_enrich_with_metadata()` in `src/ai/analyzer.py` to ensure the `at` (timestamp) and `score` fields pass through the LLM pipeline into the final JSON.

2. Competitor Clash Mode (Multi-App Scraping)
- V1 Issue: Hardcoded to scrape only a single app at a time.
- V2 Fix: Refactored `src/config/settings.py` to accept a `TARGET_APPS` array. `main.py` now loops through multiple competitors, tagging the data to allow for side-by-side market comparisons.

3. Advanced Streamlit Dashboard
- Added Time-Series tracking (`render_timeline_chart`) to visualize complaint spikes over time.
- Added Sub-Issue Drilldown (`render_sub_issue_pie`) to see the breakdown of standardized tags within parent categories.
- Added a "Fact-Checker" input to the AI Ideator: Humans can now input "Ground Truth" pricing/features to prevent the LLM from hallucinating product solutions based on user misunderstandings.

4. The Developer Backlog Generator
- Added `generate_roadmap.py`, a new standalone script that parses the AI output, isolates "Missing Features", and compiles a ranked, Markdown-formatted developer roadmap (`roadmap.md`).