# AnythingLLM Conflict Audit — 2026-09-02 (6am)

## Result: 0 new stale-info conflicts

The knowledge base has successfully evolved. Prior audits (Aug 30, Sep 1) cleared the stale
patterns and Brian answered the last open conflicts (#465/#466 now `answered`, #453/#454 answered).

## Current reality verified
- A2A hub (`agents/list` on 100.118.196.66:18087): **19 agents active** (up from 18 on Sep 1).
  New: `real-estate-intel`, `trafficstreemz` now registered.
- Profiles on disk: **48**.
- `real_estate_ga_verified`: genuinely ABSENT from all 20 databases (searched every
  `information_schema.tables`). The "TABLE DOES NOT EXIST" note in
  `ecosystem-knowledge-2026-09-01-evening.md` is ACCURATE, not stale info.

## Pattern scan results (exclude `altair-dreams/`)
- `R720`/`R720xd` → `daily-distill-2026-08-17.md` only (already answered #465)
- `DDR3`, `gamma-pipeline`, `mechanical dream`, `A2A only`, `no PostgreSQL` → **0 hits**
- `DOES NOT EXIST` → 3 files: 2 answered (#465/#466) + 1 accurate (`real_estate_ga_verified`)
- small-agent-count (`2/3/4/5/6 agents`) → 9 files, all INCIDENTAL counts
  ("Scanned 2 outbox messages", "Processed 9 agents… Skipped 2", "3 agents offline RESOLVED"),
  none describe fleet size
- `55 total agents` / `63+ profiles` / `we have 7 agents` → 0 hits

## Infrastructure gap surfaced (queued as question #472)
- `real_estate_ga_verified` (GA tax-sale verified records) referenced by the real-estate-lead
  agent's own BLOCK 10 scoreboard but never created → schema build incomplete.
- Real-estate tables FRAGMENTED: `public.real_estate_{deals,buyers,tax_liens,mobile_homes}` in
  `ecosystem_central` + duplicate `altair.real_estate_buyers` in `llm_trainer`.
- Action: question #472 (open, p50) + action_item #23 (pending) + outbox #49910 (priority=1).

## Pitfalls hit this run (now in SKILL.md)
1. `action_items.issue_id` is varchar with FK → `altair.issues.issue_id` (NOT `questions.id`).
   Use NULL and reference the question id in the `action` text.
2. `psql -t` leaks the "INSERT 0 1" command tag into `$(...)` shell captures — use `-qtAc`.

## Verified write paths (re-confirmed)
- `ecosystem_central.public.questions` (auto-increment id; this run landed #472)
- `ecosystem_central.altair.action_items` (issue_id varchar FK → altair.issues; use NULL)
- `ecosystem_central.public.successbrian_outbox` (priority=1 → altair gateway → Brian)
- A2A Node-Zero hub only supports `agents/list` + `agents/status`; `message/send` returns -32601.
  Use the PostgreSQL outbox for durable delivery.
