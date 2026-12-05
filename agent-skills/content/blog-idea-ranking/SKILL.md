---
name: blog-idea-ranking
description: Score blog ideas by traffic, affiliate revenue, and leads.
version: 1.0.0
tags: [blog, ranking, scoring, seo, affiliate, leads, ecosystem]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Blog Idea Ranking

Use when prioritizing which blog ideas to build, fund, or promote. Score each idea 0–100 across traffic, affiliate revenue, lead generation, ecosystem leverage, and execution risk.

## Scoring Model

Use weights totaling 100%:

- Traffic potential — 35%
- Affiliate sales — 25%
- Lead generation — 20%
- Ecosystem leverage — 15%
- Execution cost/risk — 5% (inverse)

Each primary factor should be transparent and explainable. Store component scores and assumptions alongside the composite score.

## Data Inputs

Read live data from:

- `public.blog_ideas` for canonical blog identities
- `public.blog_keywords` for keyword assignments
- `public.keyword_inventory` for opportunity data
- `public.blog_content_plan` for pipeline maturity
- `public.competitor_profiles` for payout, market, and lead signals
- `successbrian_os.content_decisions` for SBOS publish/skip decisions

## Outputs

- `successbrian_os.blog_idea_scoring` stores factor scores, composite score, rank, assumptions, and timestamp.
- `successbrian_os.blog_idea_ranking` joins scoring data to idea metadata.
- The rerunnable engine is `/home/successbrian/scripts/blog_scoring_engine.py`.

Run the engine after keyword, competitor, content-pipeline, or blog-idea changes.

## Workflow

1. Verify the canonical blog-idea table and current rows.
2. Check related idea sources before concluding that the list is small.
3. Join current keyword, content-plan, competitor, and decision data.
4. Normalize every sub-factor to 0–100.
5. Store raw inputs, component scores, formula version, and assumptions.
6. Rank deterministically and expose the result in a stable view.
7. Write a concise second-brain entry with the result and limitations.

## Data-Quality Rules

- Do not treat a small canonical blog-idea table as the whole opportunity set. Check `content_ideas`, `deep_research_ideas`, and `opportunity_mine` before generating or ranking more ideas.
- Preserve the distinction between canonical blog ideas, supporting keywords, content plans, and published posts.
- Normalize only after validating the current maxima; hard-coded maxima can silently distort rankings when data changes.
- Treat missing lead yield, payout, and keyword linkage as unknown data, not automatically as zero without documenting the assumption.
- Keep traffic, revenue, and lead forecasts labeled as modeled estimates unless supported by observed performance data.
- Avoid duplicate or stale second-brain entries when updating an existing topic.

## Known Current Limitations

- The canonical `public.blog_ideas` table currently contains six rows.
- Keyword inventory linkage is sparse; use the synchronization script before relying on inventory-derived scores.
- Competitor payout and lead-yield fields have uneven coverage.
- The current model is a prioritization aid, not a revenue forecast.

## Related Skills

- `seo-content-pipeline`
- `second-brain`
- `content-monolith`

See `references/ranking-formula.md` for the detailed factor definitions, normalization, and verification checklist.