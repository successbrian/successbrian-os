# Deep Research Worker V2 — 12-Chapter × 3-Pass

**Script:** `scripts/deep_research_worker_v2.py`
**Blueprint:** Resource Orchestrator System Blueprint (from AnythingLLM)
**Architecture:** Distributed worker system (not one big script)

## The 12 Chapters

1. Demographics
2. Competitive Gaps
3. SEO Analysis
4. Monetization Models
5. Market Trends
6. Technology Landscape
7. Regulatory Environment
8. User Behavior
9. Pricing Strategies
10. Distribution Channels
11. Strategic Partnerships
12. Future Outlook

## The 3-Pass Loop (Per Chapter)

Each chapter passes through three specialized models:

1. **Investigate** (model 28) — Gathers data via SearXNG, extracts facts, quotes sources. Thorough but not evaluative.
2. **Fact-Check** (model 29) — Verifies claims against independent sources. Verdict: Verified / Unsupported / Contradicted.
3. **Gap Analysis** (model 30) — Identifies missing perspectives, unasked questions, weak areas. Does not praise — finds gaps.

## Distributed Architecture

**Orchestrator** (`research_orchestrator.py`):
- Accepts research question
- Spawns 12 chapter workers as parallel background Popen processes
- Polls `scrape_logs` (event='chapter_complete', source='chapter_worker')
- Gathers results from `scrape_logs` (event='chapter_result')
- Synthesizes all 12 → critiques → finalizes → saves

**Chapter Worker** (`chapter_worker.py`):
- Runs autonomously on one chapter
- Posts each pass result to scrape_logs
- Reports completion when done

## Current State

Uses DeepSeek API for all passes. When trained GGUFs exist for models 28-30, swap to local inference by loading the brain for each pass. The architecture stays the same — models just swap in.

## Output

Final document saved to `/home/successbrian/research_{slug}_{timestamp}.md`

## Feeds Into

- Blog posts (content-creator-blog)
- YouTube/Rumble scripts (content-creator-long-video)
- TikTok/Reels (content-creator-short-video)
- Social media (content-creator-linkedin, -x, -facebook, -instagram)
- Lead qualification criteria (relationship-strategist)
- Vibe coding product ideas
- Next month's training data for all 22 models
