---
name: decision-registry
description: Use to check or record brian-locked vs agent-consensus.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Decision Registry — Brian's Governance Model

## Lock states (Brian's directive, Aug 27 2026)

- **brian-locked** = firm law. ONLY Brian can change it. Treat as immutable unless
  Brian explicitly reverses it.
- **agent-consensus** = 2+ agents agreed. Modifiable via re-deliberation. NOT law.
- **agent-proposed** = single-agent recommendation (default). Not a lock at all.
- **need-brian-confirm** = < 80% clarity on what Brian wants. This is the REVIEW
  QUEUE — go over these one-by-one with Brian at the next earliest convenience.
  Applies to decisions, models, components, anything.
- **superseded** = replaced by a newer decision.

Track clarity with the `confidence` column (0-100, NULL=unknown). Rule: confidence
< 80 → status must be `need-brian-confirm`, never `brian-locked` or `agent-consensus`.

## The golden rule
Nothing is "locked in stone" unless it is `brian-locked`. Past agents (including
past Altair and Lyra) have wrongly stamped "locked" on their own recommendations.
Model NAMES (Penny/Morpheus/Shakespeare/Prometheus) are Brian's. Hardware specs
(MI50, RTX 3060, EPYC, quants, GPU tiers) are agent RECOMMENDATIONS unless Brian
says otherwise. Brian never personally chose the MI50 — he does not know what it is.

## Escalation — challenging a brian-locked decision (Brian's rule, Aug 27)

A brian-locked decision is firm law, but it is NOT a gag order. The challenge path:

- **Threshold:** 2+ agents, each >95% confident there is a better solution than
  Brian's request → bring it to Brian with details + why.
- **Build the case first.** If not >95% sure, research until you are. Research toolkit:
  - web_search / web_extract (web fetch), other searches
  - read Postgres
  - read operation logs
  - read AnythingLLM (Brian's documented wishes)
  - inspect code
  - formulate Gemini Pro questions for Brian to copy to Gemini Pro and return answers
- **Standing mandate:** keep thinking, keep trying to improve. Do not silently comply
  with a locked decision you believe is wrong — prove the better path and escalate.

When escalating, insert a new `need-brian-confirm` (or `agent-consensus`) row that
references the original `decision_id` in `supersedes`, or raise it directly in the
session. Never silently mutate a `brian-locked` row — the change goes through Brian.

## The table
`public.decision_registry` in `ecosystem_central` (Postgres). Queryable by all agents.

Columns: decision_id, category, decision, status, locked_by, source_agents, source,
supersedes, created_at, updated_at, **confidence** (smallint 0-100, NULL allowed; CHECK
0<=confidence<=100; rule: confidence < 80 → status must be `need-brian-confirm`).

Constraints: UNIQUE on `decision_id` → use `ON CONFLICT (decision_id) DO UPDATE SET
decision=EXCLUDED.decision, updated_at=now()` for idempotent upserts.

⚠️ **The `brian_decisions` table (in the `altair` DB) is NOT usable** — owned by
`postgres` with NO grants to successbrian (SELECT/INSERT both fail "permission denied").
This registry is the real governance store. Do not try to write brian-locked rules to
`brian_decisions`.

Helper view: `public.decision_registry_active` (non-superseded, ordered by authority).

## How to use

### Check before deciding
```sql
-- What's brian-locked in a category?
SELECT decision_id, decision FROM public.decision_registry_active
WHERE status='brian-locked' AND category='hardware';
```

### Record a Brian decision (only when Brian states it in his own words)
```sql
INSERT INTO public.decision_registry (decision_id, category, decision, status, locked_by, source_agents, source)
VALUES ('decision-slug', 'category', 'the statement', 'brian-locked', 'brian', ARRAY['altair'], 'session YYYY-MM-DD');
```

### Record agent consensus (requires 2+ agents)
```sql
INSERT INTO public.decision_registry (decision_id, category, decision, status, source_agents, source)
VALUES ('decision-slug', 'category', 'the statement', 'agent-consensus', ARRAY['altair','dealsdesk'], 'source');
```

### Record a single-agent recommendation
```sql
INSERT INTO public.decision_registry (decision_id, category, decision, status, source_agents, source)
VALUES ('decision-slug', 'category', 'the statement', 'agent-proposed', ARRAY['altair'], 'source');
```

### Supersede an old decision
```sql
UPDATE public.decision_registry SET status='superseded', supersedes=NEW_ID WHERE decision_id='old-id';
```

## Seeded decisions (as of Aug 27 2026)
- brian-locked: governance-labels, model-names, gpu-source-min-12gb,
  penny-vram-min-8gb, morpheus-vram-min-12gb, department-node-separation,
  node-class-taxonomy
- need-brian-confirm (review queue): video-creation-node, coding-ladder-expansion,
  heavy-model-quantization, video-model-scope, fleet-10-model-composition,
  epyc-rome-not-naples, mi50-heavy-tier-gpu

## Pitfall
Do NOT mark anything brian-locked based on a skill file, a past session note, or an
agent's claim that "Brian approved." Only Brian's own words (this session, or an
AnythingLLM doc he wrote) qualify. If confidence < 80, mark need-brian-confirm and
queue it for the next Brian review instead of guessing.
