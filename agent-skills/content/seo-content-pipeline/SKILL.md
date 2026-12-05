---
name: seo-content-pipeline
description: Automated SEO keyword-to-piece pipeline for multi-blog content production.
tags: [seo, blog, content, pipeline]
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SEO Content Pipeline

Use when Brian wants many blogs with SEO research and all.

## Scripts

| Script | Purpose | Cron |
|--------|---------|------|
| `seo_pipeline.py` | Bridges content_ideas → pieces | 2am daily |
| `keyword_discovery.py` | Discovers keywords from HN API | 6am daily |
| `content_pipeline.py` | Stuck drafts, review queue, auto-publish | 2am daily |

## Sources (Priority)

1. `altair.content_ideas.target_keyword` — Brian's topics (AI, crypto, hardware) → PRIMARY
2. `public.keyword_inventory` (ecosystem_central) — mostly MLM noise → SECONDARY
3. `altair.content_queue` (blog_lead_review) → TERTIARY

## Key Lessons
- keyword_inventory is NOT a good SEO source — 95%+ are MLM complaint/review aggregation. Use content_ideas as primary.
- ecosystem_central requires `sudo -u postgres psql` (peer auth). altair uses psycopg2 direct.
- MLM brands excluded from pipeline: moremito, ultramito, isagenix, plexus, usana, etc.

## Domain Matching
dealsdesk → AI/hardware/server/GPU/NVMe | crypto → bitcoin/blockchain | personalfinance → stocks/forex/options | gotbackup → backup/cloud/seo | oliabo → health/fitness/blood sugar | realestate → property/wholesale/flip

## Review Gate
All pieces go through mandatory review gate (DB triggers `trg_review_gate`, `trg_review_on_status_change`). No bypass via SQL.
