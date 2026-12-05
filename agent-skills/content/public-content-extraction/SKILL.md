---
name: public-content-extraction
description: Extract public features from founder docs.
tags: [content, extraction, open-source, audit, strategy]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Public Content Extraction

## Overview

When a founder open-sources their operating system and shares strategy documents, extract REPEATABLE PATTERNS that any SMB/entrepreneur buyer can use — not specific business intelligence. The doctrine: "Share the Recipe, Never the Restaurant."

## What to Extract (PUBLIC-SHIP)

Generalizable automation features applicable to any content-driven business:

- **Content cadence systems** — structured publishing schedules, domain rotation, day-specific themes
- **Cross-posting workflows** — how content moves between platforms (teaser → long-form → SEO blog)
- **Email sequences/nurture automations** — drip sequence patterns, timing, trigger logic
- **Funnel stage definitions** — what constitutes a suspect vs prospect, handoff criteria
- **SEO scoring rubrics** — structured matrices for evaluating content topics before creation
- **Headline/topic frameworks** — how to generate and vet content angles
- **Repurposing pipelines** — how published content spawns platform-optimized variants based on engagement signals
- **Agent/OS division of labor** — what agents generate vs what systems execute
- **Quality loops** — adversarial review, verification requirements, skeptic patterns
- **Platform-specific adapters** — content physics per platform (ranking signals, winning formats, fatal mistakes)
- **Decision engines** — scoring formulas for prioritize/skip decisions
- **AEO formatting rules** — FAQ blocks, schema markup, header hierarchy for AI engine optimization
- **Blog consolidation workflows** — deduplication audits using keyword overlap, topic similarity

## What to Exclude (PRIVATE — do not ship)

- **Specific financial numbers** — revenue targets, commission amounts, lead counts, conversion rates, EPC figures
- **Specific products/affiliates** — named affiliate programs, product relationships, vendor lists
- **Founder's personal stories** — biographical details, personal journey narratives, health history
- **Scraping/enrichment techniques** — how data is collected, tool configurations, IP-level approaches
- **Operational specifics** — agent profiles, shift schedules, server configs, model assignments
- **Platform limitation workarounds** — API bypass methods, cookie/session tricks
- **Vendor vetting results** — trusted/blacklisted vendor names, reputation scores

## Classification Checklist

For each candidate feature, ask:
1. Can an entrepreneur WITHOUT this founder's specific data USE this pattern? → PUBLIC-SHIP
2. Does it reveal HOW the founder does something competitors could reverse-engineer? → PUBLIC-SHIP (the pattern)
3. Does it include the founder's specific numbers, contacts, or business intelligence? → PRIVATE
4. Is the technique generic (applicable to any business) or specific to this founder's niche? → Generic = PUBLIC; Niche-specific that reveals strategy = PRIVATE

## Output Format

Public features should include:
- Name (general, not branded)
- One-line description
- Source document reference

Private items should be listed separately as "Do Not Ship" with a brief reason.

## Ranked Output

Rank features by: (a) value to target SMB/entrepreneur buyer, (b) how cleanly it generalizes without leaking alpha. Plain text, no tables, under 500 words for the public list.

## References

- `references/extraction-checklist.md` — detailed extraction checklist with examples
- `references/classification-examples.md` — before/after examples of public vs private classification
