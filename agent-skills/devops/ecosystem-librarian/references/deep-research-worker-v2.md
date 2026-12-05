# Deep Research Worker v2 — 12-Chapter × 3-Pass

Implements the Resource Orchestrator System Blueprint (from AnythingLLM) using current stack (no Redis/Celery).

## Architecture

For each of 12 chapters:
  1. INVESTIGATE (model 28) — search via SearXNG, gather facts, extract sources
  2. FACT-CHECK (model 29) — verify claims against independent sources
  3. GAP ANALYSIS (model 30) — find missing perspectives, weak areas

Then:
  SYNTHESIZE all 12 chapters into coherent document
  CRITIQUE full draft (devils-advocate model 27)
  VERIFY weak points via re-search
  PRODUCE final polished document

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

## Three-Pass Roles per Chapter

| Pass | Role | Mental Model | Trained Model |
|------|------|-------------|---------------|
| 1 | Investigator | Gather everything. Dont judge, just collect. | 28 |
| 2 | Fact-checker | Prove it. I dont believe anything. | 29 |
| 3 | Gap Analyst | Whats missing? What questions werent asked? | 30 |

## Current Implementation

Script: scripts/deep_research_worker_v2.py
Uses DeepSeek API with role-specific system prompts.
When trained GGUFs exist, swap each llm() call to load the specific model.

## Output

Saved to /home/successbrian/research_<slug>_<timestamp>.md
Posted to scrape_logs via task_reporter.py on completion.

## Comparison to v1

v1 was flat 5-step: search, read, merge, critique, final.
v2 is recursive 12x3: each chapter through all three passes, then full synthesis.
v2 produces deeper, more verified research but takes 3-5x longer (currently ~20-40 min via API).
