---
name: sbos-upgrade-intake
description: "Use when Brian asks to upgrade. Integrate, never duplicate."
version: 1.0.0
tags: [sbos, initiatives, integration, dedup, workflow]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Upgrade Intake — Integrate, Don't Duplicate

## Trigger
Brian asks for ANY new feature, upgrade, workflow, system change, or "make X work
better together" request.

## Core rule
NEVER create a new initiative/goal before investigating what SBOS already has.
SBOS has a massive existing backlog — Initiative 15 (Architecture Flip) alone has
~1002 goals. Most "new" asks already exist somewhere. Integrate the ask into
existing work and consolidate where possible.

## Steps (always in this order)

1. CONSULT the second brain: `altair.second_brain` for tags `business_rule`,
   `initiative`, `integration`, `dedup`.
2. QUERY all initiatives with goal counts (initiatives/goals live in the `ecosystem_central`
   DATABASE, not altair's public schema — connect `-d ecosystem_central`):
   `SELECT i.id, i.name, i.status, i.type, i.lead_agent, (SELECT COUNT(*) FROM brian_goals g WHERE g.initiative_id=i.id) AS goals FROM initiatives i ORDER BY i.id;`
3. CHECK Initiative 15 ("Architecture Flip - Initiative & Graph Integration") — the
   1002-goal master. It already covers: Event Bus (111), Identity Service (110),
   People Unified cleanup (83), Unified Ingestion (250), CRM (ClientForceAI 127 /
   pipeline 1714), Vibe Coding (286-289), Health Dashboard (200), Contact
   Verification (101).
4. CHECK the planning initiatives (23-28: Revenue, Content Factory, Social Media,
   Affiliate, Ecosystem Hygiene, Vibe Coding Enterprise).
5. SEARCH existing goals for related terms:
   `SELECT id, title, initiative_id FROM public.goals WHERE title ILIKE '%<term>%' OR description ILIKE '%<term>%';`
6. MAP the ask: full duplicate / partial overlap / genuinely new?
7. INTEGRATE — link new goals under the existing initiative
   (`UPDATE public.goals SET initiative_id=<existing> WHERE id=<new>`).
   CONSOLIDATE — merge/archive duplicates (`UPDATE public.initiatives SET status='archived'`).
8. Only create a NEW initiative/goal after confirming zero overlap, with explicit
   note of the search that was done.

## Write-back (mandatory)
After integrating, record what was found + linked + consolidated in
`altair.second_brain` (tags: `business_rule`, `dedup`) so future sessions see the map.

## Pitfalls
- Altair created Initiative 34 (Ecosystem Unification) on 2026-09-14 duplicating 15/27 —
  reconciled by re-linking goals 1790-1795 to 15 and archiving 34. Do not repeat.
- DB BACKSTOP (enforced, 2026-09-14): triggers `initiative_dedup_guard_trigger` and
  `goal_dedup_guard_trigger` on public.initiatives/goals. They BLOCK exact-name
  duplicates (RAISE EXCEPTION) and LOG near-duplicates (pg_trgm similarity > 0.6) to
  public.duplicate_intake_alerts. This fires for every INSERT/UPDATE regardless of who
  inserts — so even a missed investigation can't silently create a duplicate.
- Initiative IDs are NOT auto-increment (sequence out of sync) — always specify explicit id
  after checking `SELECT MAX(id)`.
- Initiative status: planning/active/gated/blocked/archived (NOT "planning" for goals).
- Report the consolidation to Brian: what already existed, what was linked, what's genuinely new.
