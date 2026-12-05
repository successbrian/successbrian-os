---
name: advisory-board-system
description: Use when building Brian's advisory board + build engine.
version: 1.0.0
author: Altair
tags: [advisory-board, board-of-directors, build-engine, sbos, orchestration, leverage]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Advisory Board System (Brian's meta-product)

A virtual board of directors that reviews a business's data daily, proposes fixes, and hands them to
the build engine (Lyra + Kilo Code) to build. This is the CORE product — not "an assistant," but a
self-correcting business system.

## Core thesis (non-negotiable framing)
- "Impressive once" = ASSISTANCE (a consumed answer; the user still does the work).
- "Moving the dial daily" = LEVERAGE (a reusable tool running 24/7, honed daily, compounding).
- The build engine is the CONVERTER: advice → module_spec → Lyra+Kilo Code build → reusable tool → 24/7 → honed daily → recipe library absorbs it.
- Metric = BUILDS SHIPPED THAT PRODUCE ONGOING RESULTS, not advice given.

## Architecture tiers
1. NON-TECHNICAL USER (entrepreneur/coach/influencer) — talks + reads a plain-language dashboard. Never touches code.
2. ALTAIR = translator/guide/PM — plain-language interview → `module_spec`; presents results in plain language.
3. LYRA = build orchestrator (a real Hermes agent) — reads the spec, plans Kilo Code prompts, waits, reviews, QAs, re-prompts. Does NOT write code.
4. KILO CODE = code generator.

## The loop (the loop is the product, not the first answer)
detect → over-generate (wide array) → under-commit (1-2 fixes) → persist/adapt → compound.

## Key principles (validated 2026-09-17)
- **BOARD PROPOSES, ALTAIR DISPOSES.** Board = breadth (narrow domain lenses, some junk — fine);
  Altair = depth + full cross-domain context + known pitfalls + standing rules. The 90% gate forces
  every recommendation through Altair's deeper knowledge. Don't over-invest in perfect board members —
  invest in Altair's context + the gate.
- **90% GATE.** Altair approves at ≥90% agreement → "go go go". Below 90% → HOLD: verify or ask
  (one question at a time). External actions (post/publish/outreach) and unverified data always fall
  below 90%. Board members need COMPARISON data (e.g. sold comps) or they'll trust bad labels.
- **THE LOOP IS THE PRODUCT.** The first answer is a byproduct. Altair's hold carries the REASON;
  each member metabolizes it (learn → adapt → request the data it needs). That calibration is the moat.

## Board member anatomy
- FIRM personality core (role/values/style — stable) + BENDABLE edges (tone/emphasis — bend with
  consistent feedback). Maps to fact-vs-opinion: core = stable fact, edges = volatile opinion (short
  expiry, re-verified).
- DOMAIN LENS: reads daily Altair conversations through its own lens; extracts domain-relevant prefs only.
- PREFERENCE STORE: extracted prefs stored with confidence; repetition hardens, one-offs stay
  tentative (reuses the decay/review machinery).

## Cadence
- 6 scheduled slots/day with DISTINCT domain focus (digest+issues / revenue / content / infra / leads / consolidate+escalate) so nothing is re-chewed.
- EVENT-DRIVEN wake-ups for urgency (meet when something breaks/flips, not just on clock).
- Two-round TEAM deliberation: members propose → Altair holds w/ feedback → board deliberates as a
  TEAM with the LEAD member (domain owner) weighted highest → Altair approves/holds again.

## Issue log + watch window (the closed loop)
- Canonical issue log = `public.issues` (NOT second brain — that's for distilled lessons).
- Lifecycle: open → in_progress → fixed → WATCHING (watch_until = fixed_at + 28d) → resolved
  (survived) OR reopened (recurred; recurrence_count++, escalate).
- Board reviews the log daily. Even if an issue "seems gone," keep watching 14-28 days to catch
  silent regression — this is the difference between "we think we fixed it" and "we know it's dead."
- On confirmed resolve, write the lesson to second_brain + fix_registry.
- Fragmentation is the enemy: multiple issue tables exist (public.issues, recurring_problems,
  fix_registry, recheck_registry, lyra_issue_routing, deal_desk_issues) — unify on public.issues.

## Generic-at-first, bends-per-user
- Ship GENERIC (loop + schema + watch window + 3 TEMPLATE members) in successbrian-os.
- BEND per user: domains (roles stay, meaning bends — a coach's CRO = client revenue), data
  (discovered, not assumed), issues (log starts empty), preferences (learned).
- Onboard interview seeds domains+data; daily loop + feedback hones. Generic board = recipe; user's
  ecosystem = restaurant.

## "Board of Directors" — Disambiguation

Brian may use "board of directors" colloquially. Three possible meanings in this ecosystem — **always clarify which he means before deep-diving**:

| Meaning | Where it lives | What it tracks |
|---------|---------------|----------------|
| **Hardware board** (literal) | `ecosystem_central.altair.board_lifecycle` | Physical board swap status (e.g. X79 Chinese ATX, `pending_swap` for 51+ days as of Sep 19) |
| **Deliberation body** (VP huddles) | `public.huddle_sessions`, `public.huddle_vps`, `public.deliberation_sessions` | VP deliberation cycles, agreements, minimums, weekly reviews |
| **Advisory board** (meta-product) | This skill + `ecosystem_central` initiatives | The core product: virtual board reviews business data daily, proposes fixes, hands to build engine |

If Brian's question is vague ("how's the board?"), reply with all three statuses in 3 lines and ask which he means. Never assume.

## Pitfalls
- The board's first answer will be mediocre — that's EXPECTED (breadth). Value is in the feedback loop, not the first answer.
- Board members trust bad labels unless wired to COMPARISON data. Data access is what makes them suspicious instead of fooled.
- Frequency alone ≠ faster fixes. Focused slots + event triggers + weighted-team synthesis is the win.
- A bug surviving despite repeated asks = missing VERIFICATION loop, not missing advice. Build the watch window before adding more advisors.
- **board_lifecycle staleness**: A board entry stuck in `pending_swap` for 30+ days is NOT being worked on. Report staleness as a number (days) not a status label. Verified Sep 19 2026: X79 Chinese ATX pending 51 days.
- **BOARD ACTIVE ≠ BOARD PRODUCING**: Sessions completing ≠ decisions extracted. A running board can have 83%+ empty summaries, 440/441 pending tasks, 0/81 followups resolved while appearing healthy via session counts. Always verify: summary_fill_rate, task_completion_rate, followup_resolution_rate. Verified Sep 19 2026: 316/382 empty summaries, 1/441 tasks done (Aug 8), 0/81 followups resolved.
- **Decision pipeline can be decorative**: Schema for session→summary→task→followup→action_item can exist with no engine executing any leg. Check for a processor cron/daemon before assuming the pipeline works. Verified Sep 19 2026: no huddle_task_processor or followup_resolver found.
- **Revenue silence**: Revenue tables (stream_revenue, revenue_velocity, content_revenue, ecosystem.revenue) may be empty even when the board claims to track revenue. Always verify revenue data exists in a board-facing table.
- **Huddle sessions can complete without producing**: The enrichment-specialist pair runs 5x daily, all sessions COMPLETE in ~20 seconds, but 83% produce empty summaries and zero followups. A session that completes but produces no summary/task/followup is a fire-and-forget chat, not a working board meeting. Verify that completed sessions produce downstream records.
- **Reserved ≠ Occupied**: rack_slots can be RESERVED without being counted as OCCUPIED in rack_capacity_view. Physical hardware on a desk or in a reserved slot may not appear in capacity metrics. Always cross-check rack_slots against rack_capacity_view and physical reality.
- **Colibri and unregistered machines**: Machines can exist in Brian's notes and conversations but have zero database records (build_instances, machine_networking, etc.). If an agent is mentioned but not found in any table, register it before trying to monitor it.
- **x79_cluster_build_plan has multiple status flavors**: Components marked 'complete' (motherboards, CPUs) are ON HAND. Components marked 'needed' require purchasing. The plan mixes sourced vs needed — always filter by status before summing costs. Verified: 2/10 components complete, 8/10 needed, ~$2,236 remaining for 4 nodes.
- **X79 DIMM slots**: The 4 Chinese ATX X79 boards have 4 DIMM slots (64GB max, 4x16GB DDR3 ECC). NOT 8 DIMM slots. The Supermicro X9DR3-F boards (Nodes 5-8) have 8 DIMM slots (256GB max). These are DIFFERENT hardware — do not mix specs. User corrected Sep 19 2026.
- **Plan price vs market price**: x79_cluster_build_plan.unit_price_usd is a PLANNING price (often from eBay listings). dealsdesk.price_reference has VERIFIED sold-price medians with 47-107 samples. Always cross-check before purchasing. Verified Sep 19 2026: M40 24GB plan $135/ea vs market avg $193-199/ea (107 samples). Gap: ~$60/GPU.
- **Hardware spec drift**: Physical hardware specs (RAM, DIMM slots) can be corrected by Brian mid-session. When corrected, update ALL tables referencing that spec (build plans, rack slots, component tracking, canonical specs). One correction ≠ one fix. Verified Sep 19 2026: 4 DIMM correction required updates to x79_cluster_build_plan, rack_slots, build_component_tracking, and second_brain canonical spec.
- **"Board of directors" is ambiguous**: Brian may mean hardware boards, deliberation body, or advisory board. Clarify before deep-diving. See "Board of Directors — Disambiguation" section above.

See `references/competitive-analysis-2026-09.md` for the verified market research.

## Support Files
## Support Files
- `references/competitive-analysis-2026-09.md` — Verified market research.
- `references/board-disambiguation-2026-09-19.md` — Session findings for the three "board" meanings: hardware board (X79 ATX, pending_swap 51 days), deliberation body (huddles, 0 upgrades, empty summaries, 0 followup resolutions), agent attendance (5/10 active, stale timestamps). Verified Sep 19 2026.
- `references/board-pipeline-breakage-2026-09-19.md` — Diagnostic of huddle→task→followup→action_item pipeline. 441 tasks (440 pending), 81 followups (0 resolved), 382 sessions (316 empty summaries), no processor engine found. Root cause: post-session processing has no execution engine. Verified Sep 19 2026.
- `references/huddle-health-check.md` — SQL query template for checking board health: summary fill rate, task completion, followup staleness, agreement content, revenue presence, graph population, board lifecycle staleness.
- `references/hardware-infra-diagnostic.md` — Pattern for diagnosing hardware state when SBOS terms are ambiguous (e.g. "boards on desk" vs board_lifecycle vs build_instances). Covers: x79_cluster_build_plan status tracking, rack slot vs capacity view mismatch, unregistered machines (Colibri), and the diagnostic query pattern for checking if physical hardware is represented in the database. Verified Sep 19 2026.
- `references/huddle-pipeline-diagnostic.md` — Audit pattern for verifying that a session pipeline (session→summary→task→followup→action_item) has an execution engine. Checks: processor cron existence, daemon processes, status flow through each stage. Verified Sep 19 2026: no huddle_task_processor or followup_resolver found in ecosystem.
- `references/price-verification-pattern.md` — Pattern for verifying hardware prices before purchase: plan price (x79_cluster_build_plan.unit_price_usd) vs market price (dealsdesk.price_reference avg/min/max). Always cross-check eBay listings against dealsdesk.price_reference before buying. Verified Sep 19 2026: M40 24GB plan $135 vs market $193-199.
- `references/price-verification-pattern.md` — Pattern for verifying hardware prices before purchase: plan price (x79_cluster_build_plan.unit_price_usd) vs market price (dealsdesk.price_reference avg/min/max). Always cross-check eBay listings against dealsdesk.price_reference before buying. Verified Sep 19 2026: M40 24GB plan $135 vs market $193-199.
