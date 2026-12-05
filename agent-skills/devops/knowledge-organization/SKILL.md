---
name: knowledge-organization
description: "Use when organizing the ecosystem knowledge system."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [knowledge, second-brain, anythingllm, taxonomy, routing, hygiene]
    related_skills: [second-brain, anythingllm-workspace-management, librarian]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Knowledge Organization — the routing + taxonomy contract

The ecosystem stores knowledge in MANY places. The failure mode is not storage — it is
ROUTING: durable facts end up buried in content files (e.g. cloning goals were lost in
`social/2026-08-18/clone-voice-script.md` until manually recovered). This skill is the
single contract for what goes where, so critical context never falls out of reach.

## The five layers and what each is FOR

| Layer | Store | What belongs there |
|-------|-------|--------------------|
| **Structured truth** | PostgreSQL `altair.second_brain` | Durable facts, goals, rules, learnings — tagged + expiring |
| **Immutable decisions** | `altair.brian_decisions` | Brian-locked non-negotiables (never edited) |
| **Semantic context** | AnythingLLM workspaces | Narrative, prose, long-form docs (RAG) |
| **Procedures** | Skills (`SKILL.md`) | How-to, exact commands, pitfalls |
| **Task state** | session history + `memory/YYYY-MM-DD.md` | Progress, "what I did today" (NEVER second_brain) |

## Routing rules (the hard contract)

1. **Durable Brian fact / goal / hard rule / preference** → `second_brain` with tag
   `brian-fact`. If I need it every turn, ALSO mirror to Hermes memory.
2. **Brian-locked non-negotiable decision** → `brian_decisions` (immutable once answered).
3. **Narrative / prose / long-form context** (a strategy doc, a research dump) → AnythingLLM.
4. **Procedure / how-to / exact commands** → a skill.
5. **Task state / progress / "done today"** → session history + daily memory file. NEVER
   pollute second_brain with operational snapshots.
6. **Operational snapshots** (`quick-scan`, `system_state`, health-check results) → a log
   table, NOT second_brain. The weekly-briefing aggregator already filters these out.

## The canonical tag vocabulary

Always tag second_brain entries from this set (plus freeform specifics):

- `brian-fact` — durable, always-current fact that must never be lost (the index)
- `goal` · `project` · `event` · `hard-rule` · `preference` · `persona`
- domain tags: `consulting` `mlm` `cloning` `content` `ai-market` `seo` `hardware` `positioning` `infrastructure-plumber`

The **Brian Facts index** is exactly:
```sql
SELECT topic, category, content, confidence, verification, expires_at
FROM altair.second_brain WHERE 'brian-fact' = ANY(tags) ORDER BY category, topic;
```
This is the FIRST query on session startup (before CONSULT). If a fact is not in this
index, it is not durable.

## AnythingLLM workspace taxonomy

One workspace per knowledge domain, named `<domain>` slug, never a dumping ground.
Required workspaces: `sbos-architecture`, `agent-ecosystem`, `hardware-fleet`,
`brian-facts` (mirror of the index), `content-strategy`, `voice-cloning`,
`consulting`, `ai-market`, `mlm`. Empty workspaces are archived, not left dead.

## Maintenance cadence (weekly)

Run the hygiene pass every week:
1. Dedupe second_brain (same topic + same content).
2. Expire stale entries (`expires_at = now()`), never DELETE.
3. Backfill: scan `memory/*.md`, session history, and `social/*` for durable facts not
   yet promoted to second_brain.
4. Filter noise: move `system_state`/`quick-scan` rows out of the fact surface.
5. Re-verify facts nearing expiry (flag in `altair.recheck_registry`).

## Verification

After any reorganization, prove it:
- `SELECT count(*) FROM second_brain WHERE 'brian-fact' = ANY(tags)` returns the full index.
- AnythingLLM workspace list shows no dead (0-doc) workspaces except intentionally archived.
