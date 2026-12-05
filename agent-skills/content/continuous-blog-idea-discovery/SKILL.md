---
name: continuous-blog-idea-discovery
description: Continuously discover unique SEO blog ideas.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Continuous Blog Idea Discovery

## Trigger

Use when Brian asks the ecosystem to keep finding unique blog ideas, expand SEO topics beyond the current inventory, or make idea discovery a continuous `successbrian_os` capability.

## Core correction from the operating loop

Do **not** answer that the request is already complete merely because a narrow ideation script exists. A component such as `blog_ideation.py` may generate ideas from one data source, but that is not the same as an ecosystem-wide, continuously running discovery, deduplication, scoring, brief-generation, and write-back system.

The requested end state is:

```text
continuous sources → normalization → deduplication → scoring → brief → queue → verification → SBOS write-back
```

The engine may discover and queue ideas, but it must not publish without Brian's review gate.

## Required scope

The engine must explicitly cover Brian's topics, including:

- crypto
- forex
- AI and agent workflows
- technology
- RAM and DDR generations
- NVMe and storage
- hardware deals, inventory, benchmarks, and builds
- other Brian-approved verticals

It must not silently collapse into the existing MLM/wellness-heavy keyword pool. Treat the current inventory as one input, not as the whole topic universe.

## Source inputs

Harvest from multiple independent sources:

- `ecosystem_central.keyword_inventory`
- `public.blog_ideas`, `public.blog_keywords`, `public.blog_content_plan`
- `altair.content_ideas` and `altair.content_queue`
- competitor profiles and weakness data
- `search_execution_log` and live search results
- HN Show HN, GitHub commits, public questions, forums, reviews, and comments
- DealsDesk pricing, inventory, and hardware observations
- Brian's current approved topics and product/domain boundaries

Require a real audience question, fresh angle, verifiable gap, or proprietary observation. A phrase is not automatically a useful blog idea.

## Discovery cycle

1. Harvest candidate phrases, questions, URLs, and timestamps.
2. Normalize case, punctuation, spelling, topic labels, and product names.
3. Canonicalize by topic + intent + keyword + competitor + angle.
4. Check existing ideas, keywords, content plans, published slugs, and recent rejected candidates.
5. Reject exact and near-duplicates; consolidate near-duplicates into one canonical candidate.
6. Score demand, uniqueness, intent, competition, freshness, evidence quality, topical fit, and ecosystem relevance.
7. Generate a structured brief with title, target keyword, secondary keywords, intent, outline, evidence, sources, competitor gap, confidence, and next action.
8. Insert the brief into the appropriate content queue with status `candidate`, `brief_ready`, or `queued`; never mark it published.
9. Write the discovery event and evidence to `public.second_brain`. Use `altair_intake.py` for any build, integration, repair, or verification task.
10. Surface only high-confidence deltas to Brian. Routine healthy sweeps should be quiet.

## Scoring rules

- Treat 50,000 monthly unique views as a **target or potential**, never as a verified result.
- Require live ranking, impression, or traffic evidence before calling a view estimate validated.
- Never claim uniqueness from wording alone; compare topic, intent, angle, keyword, and slug.
- Prioritize original benchmarks, real hardware data, current inventory, operational failure logs, and proprietary comparisons.
- Prefer specific, answerable questions over generic commentary.
- Keep verified demand separate from inferred demand.
- Penalize stale sources, unsupported claims, and duplicate angles.

## Structured brief contract

Every accepted candidate should carry:

- `title`
- `target_keyword`
- `secondary_keywords`
- `search_intent`
- `content_angle`
- `outline`
- `evidence_summary`
- `source_urls`
- `retrieved_at`
- `competitor_gap`
- `uniqueness_score`
- `demand_score`
- `competition_score`
- `freshness_score`
- `confidence`
- `status`
- `next_action`

External claims must retain source URL and retrieval timestamp.

## Integration rules

- Integrate with the existing blog/SEO pipeline and SBOS. Do not create a competing blog database or a second independent idea system.
- Use `successbrian_os` as the continuous discovery/orchestration layer.
- Keep simple database/search/process steps in the high-volume work queue. Use n8n only for complex branching, retries, webhooks, and multi-stage orchestration.
- Preserve the Brian review gate. The engine creates and prioritizes briefs; it does not publish automatically.
- Consolidate duplicate ideas instead of inflating the idea count.

## Verification checklist

After implementation or a discovery run, verify all of the following:

- the scheduler exists and has a recent healthy heartbeat;
- new rows appear in the intended brief/queue tables;
- duplicate checks reject exact and near-duplicate candidates;
- every external claim has a source URL and timestamp;
- crypto, forex, AI, tech, RAM, NVMe, and hardware coverage is represented;
- no candidate is marked published without Brian approval;
- SBOS and second-brain write-backs succeed;
- the next run is enabled;
- a dry run and at least one real run both complete without silent failures.

## Pitfalls

- **Narrow-component false positive:** Do not mistake `blog_ideation.py` or a populated table for the requested continuous ecosystem engine.
- **MLM bias:** Do not seed only the existing MLM/wellness phrases into a system intended for the whole ecosystem.
- **Traffic inflation:** Do not invent rankings, impressions, traffic, or 50K-view validation.
- **Duplicate inflation:** Do not create many near-identical ideas to make the pipeline look productive.
- **Premature publishing:** Do not bypass Brian's review gate.
- **Wrong storage:** Do not write research narratives as standalone Markdown in the home directory; use structured SBOS/second-brain records.
- **Wrong routing:** Do not put simple shell/SQL/HTTP/process work into n8n.

## Supporting reference

See `references/autonomous-unique-blog-idea-engine.md` for the concrete implementation and verification pattern from the September 2026 discovery review.

See `references/sbos-blog-keyword-bridge.md` for the verified SBOS ↔ keyword research ↔ blog idea integration pattern (canonical ownership, bridge rules, safe sync behavior, and verification queries).

## Additional pitfalls

- **Orchestration-vs-identity false positive:** Do not mistake `successbrian_os.blog_state` coverage for blog idea coverage. `blog_state` rows (76 in the verified dataset) include architecture/planning goals and their IDs do not overlap with `public.blog_ideas.id` (1–6). `blog_ideas` is the canonical content identity; `blog_state` is orchestration metadata. Any dashboard linking these must join through explicit verified relationships, not assumed ID alignment.

- **Substring bridge false positive:** Do not infer a working keyword bridge from substring or fuzzy phrase matching between `keyword_inventory` and `blog_keywords`. In the verified dataset, exact-phrase overlap was 0 despite both tables covering overlapping topics. A zero-match result signals a namespace or format collision that must be resolved at the data model level before claiming the bridge works.
