---
name: key-player-rolodex
description: "Use when managing the inner-circle rolodex (not leads)."
version: 1.0.0
tags: [crm, relationships, inner-circle, rolodex, key-players, watchlist]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Key Player Rolodex

## What it is (and is NOT)

Brian's "rolodex" = the ~500 people he ALREADY has a relationship with and wants to grow
stronger — the inner circle where the work is DEEPENING, not acquiring.

NOT ContactFlowCRM: that is the OUTBOUND lead list (phone/email daily grind, acquisition).
The rolodex is a RECIPROCAL exchange network — sharing the inside scoop / latest findings
both ways, working closer together, the deep business that matters.

When Brian discovers something new (Colibrì, OpenClaw, a hardware insight), the rolodex
answers: "who in my inner circle should get this scoop?" and "what did they share that I owe back?"

## Schema (altair DB)

- `key_players` — tier (A/B/C), why_they_matter, relationship_state, relationship_goal,
  the_angle, contact_info, last_touch_date, next_touch_date, cadence_days (default 14),
  last_checked_date, status, notes.
- `key_player_touches` — an EXCHANGE log, NOT a call log. touch_type ∈ shared-insight /
  received-insight / collaborating / call / msg / email / meeting / planted-seed, plus
  summary + next_step.
- `key_player_identifiers` — name / alias / company / domain / email / handle, normalized
  lowercase, so one person matches across news / email / search / intel.
- `kpg_nodes` + `kpg_edges` — the people GRAPH, not a tree. node_type ∈ person/org/domain/
  topic/project; edges carry edge_type (owns / works_at / involved_in / active_on /
  connected_through) + a label ("via Got Backup"). Joel → Got Backup (owns) and → email
  marketing / web hosting (involved_in). "Who else is connected to X through Y" = a graph
  walk; shared edges reveal 2nd/3rd-hop links never written down.

## Tiering

- A (~10-25): deep — Altair briefs Brian before every interaction; Lyra reminds proactively.
- B (~50-100): warm — weekly/monthly review.
- C (the rest): long tail — Lyra sweeps "untouched in 60/90 days" so nothing goes cold.

## Cadence ("stay abreast every 2 weeks minimum")

- `cadence_days` default 14. ~500 ÷ 14 ≈ 36 players/day rotating, so nobody exceeds 2 weeks.
- A "check" per player = (1) signal matches (email / news / intel), (2) fresh look (search
  name + company + domain), (3) surface anything new to Brian + log to touches, else just
  update `last_checked_date` so it never silently goes stale.

## Watchlist-first pipeline

Incoming content (news / email / search / intel dumps) matches `key_player_identifiers`
FIRST — before it reaches AnythingLLM. Match → surface to Brian with the full file + log.
No match → it sinks into the ocean.

Oceans (do NOT put rolodex data here): AnythingLLM (millions), second_brain (large),
people_unified.people.people (millions). The rolodex is the SHORT high-signal list on top.

## Pitfalls

- Do NOT drift this toward a lead list. It is reciprocal, not outbound.
- Touches are an EXCHANGE log — record what was SHARED and RECEIVED, not just calls made.
- Seed template = Joel Therien (record #1, tier A). Full definition in second_brain #153.
- Identity matching needs name + company + domain (a person appears many ways).
