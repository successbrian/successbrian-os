---
name: task-delegation
description: "The canonical SBOS task-delegation protocol (Brian's ruling, 2026-12-05): Sonic decomposes work and writes it as tasks to Einstein, Sonic, Morpheus, and Penny through the ecosystem's real queue/bus machinery in tools/sbos_common.py, routes each task by context size and judgment depth, then collects and integrates the results. Every other skill points here instead of inventing its own delegation logic."
version: 1.0.0
author: Spencer (per Brian's ruling, 2026-12-05)
metadata:
  hermes:
    tags: [delegation, sonic, einstein, reap, morpheus, penny, queues, routing, sbos]
---

# Task Delegation — the canonical protocol

**Brian's ruling (2026-12-05): to make Sonic's timing faster, ALL skills are upgraded so that Sonic writes tasks to Einstein, Sonic, Morpheus, and Penny — and the ecosystem is updated as necessary to support that.**

Sonic is single-slot: every agent turn in the ecosystem queues on the one Sonic instance (llama-server :11439, window 98,304). Sonic's own turns are therefore the scarcest resource in the fleet. The fix is written-task delegation: Sonic spends its turn on decomposition, routing, and integration — the judgment work — and writes everything else into the ecosystem's task machinery for the other engines. This skill is the ONE protocol every skill follows; do not invent per-skill delegation logic.

## The general law — ALL surfaces, ALL processes (Brian's ruling, 2026-12-05 10:12 CST)

This protocol is not a skills-only pattern. **All surfaces run Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and ALL processes write tasks, not just skills, so the Sonic process returns a response as quickly as possible.**

Any process running on Sonic — a heartbeat, a chat turn, a scheduled wakeup, a spun-up agent session, Telegram message handling — decomposes its work into written tasks routed to Einstein / Sonic / Morpheus / Penny instead of grinding inline on the Sonic slot. Sonic's job, on every surface: **decompose, dispatch, integrate, respond fast.** A Sonic process that spends its slot doing bulk extraction, research, enrichment, or verification inline is violating the law; that work belongs in the queues and bus packets defined below, and the process should return its response (or its dispatch confirmation) as soon as the tasks are written and its own Sonic-tier part is done.

Skills are one instance of the law: the standard delegation block carried by every skill in this library is this section, applied to skill work.

## The four tiers

| Tier | Engine | Window | Use it for |
|---|---|---|---|
| Judge / deep | **Einstein** (REAP 150B via Colibri, on gamma) | deep passes, packet-sized | Judgment calls, deep verification, second-opinion verdicts, audits — anything where being right matters more than being fast |
| High-context | **Sonic** (qwen-a3b, :11439) | 98,304 (working context ~65K) | Work that genuinely needs the big window: long-document synthesis, multi-source integration, the decomposition and integration steps themselves |
| Bulk | **Morpheus** (:11437) | 32,768 | Lower-context work: extraction, classification, summarization of bounded inputs, per-item processing |
| Bulk | **Penny** (:11438) | 32,768 | Same class as Morpheus; the two scale HORIZONTALLY — many instances under Proxmox on the DL380 rip through big workloads by instance count, not by a bigger seat |

Routing rule (standing, 2026-12-04): work needing ~65K context runs on Sonic; lower-context work runs on Penny/Morpheus. If a task's context does not fit a 32K window even after `budget_prompt` trimming, it is Sonic-tier or it gets split into smaller tasks — never stuffed into a bulk queue whole.

## The machinery (all in `tools/sbos_common.py`, DB `ecosystem_central`)

Everything below exists and is in production use. Never write a task into a table or function that is not listed here.

### Engine queues — `successbrian_os.<engine>_queue`

One table per engine: `successbrian_os.morpheus_queue`, `successbrian_os.penny_queue`, `successbrian_os.sonic_queue`, `successbrian_os.reap_queue`. Rows carry `created_by, kind, title, payload (jsonb), source_ref, priority, status (queued/claimed/done/failed/cancelled), claimed_by, result`.

Write with the named wrappers (they create the table if missing and return the job id):

```python
import sys; sys.path.insert(0, "tools")
import sbos_common as S

job_id = S.penny_enqueue(created_by, kind, title, payload=None, source_ref="", priority=100)
job_id = S.morpheus_enqueue(created_by, kind, title, payload=None, source_ref="", priority=100)
job_id = S.sonic_enqueue(created_by, kind, title, payload=None, source_ref="", priority=100)
# generic form: S.engine_job_enqueue(engine, created_by, kind, title, payload, source_ref, priority)
```

Queue priority: higher number claims first, then oldest (default 100). Workers claim/finish with `engine_job_claim(engine, worker, kinds, limit)` / `engine_job_finish(engine, job_id, result, ok)` (and the per-engine wrappers `penny_claim`, `penny_finish`, …). **The delegating agent collects results by reading its jobs back** — poll the queue table for the job ids it created until `status` is `done`/`failed`, then read the `result` column (`S.pg_rows("SELECT id, status, result FROM successbrian_os.penny_queue WHERE id = %s", (job_id,))`).

### Einstein — gamma-bus feeder packets (NOT the reap queue)

Einstein sits on gamma and is reached through the node bus, `bus.events`:

```python
packet = S.build_reap_packet(prompt, source="<your-source>", probe_id="<unique-id>",
                             section=None, chain_index=0, chain_total=None,
                             item_ref=None, max_tokens=None, thinking=False)
event_id = S.dispatch_reap_packet(packet, source="<your-source>", target="gamma", priority=4)
```

- Packet ceiling: `max_tokens <= REAP_MAX_TOKENS` (4000) per packet — a bigger ask raises. The 4000 ceiling is Brian's ruling (2026-12-06: generous budgets for the judgment seat; the old 500 cap was an agent-side standard, never his). Split deep work into sections/chains (`section`, `chain_index`, `chain_total`) instead of writing one giant packet.
- Bus priority lanes (Brian, 2026-11-15 — pick ON PURPOSE; silently inheriting the default is the named failure): 30/20/10 = live chat work; 5 = the intake pipeline; **4 = project work with a waiting deliverable (the dispatch default)**; 3 = recurring upkeep that can wait a cycle; 1–2 = pure filler.
- Correlate Einstein's output by `probe_id`; verdicts return through the bus / second-brain like other REAP passes. A verdict is a judgment input to the delegating agent — it is integrated and reported, never auto-executed past the agent's own review.

### The CREATOR_SCOPE rule (coded, Brian 2026-11-08)

`engine_job_enqueue` enforces `CREATOR_SCOPE = {"sonic": {"morpheus", "penny"}}`: **a creator named `sonic` may only create Morpheus and Penny jobs.** A job too complicated for that split is PASSED UP (escalation), never turned into a Sonic-made REAP/sonic queue job. That is why Einstein work from Sonic goes through bus feeder packets (above), not `reap_enqueue`. Other creators (altair, meghan, lyra, a named worker) are unscoped and may enqueue to any engine — `created_by` always names the actual creator.

### Context budgeting helpers

- `S.estimate_tokens(text)` — rough token count for routing decisions.
- `S.budget_prompt(text, tier_tokens=SONIC_KV_AUTO)` — trims a prompt to a tier budget whole-fact at a time (SONIC_KV_AUTO = 16,000). Budget every payload before enqueueing it; a queue job whose payload busts the worker's window fails instead of degrading.
- `S.sonic_slot_status()` — check whether Sonic's slot is busy/hogged before deciding to keep work in-turn vs delegate it.

## The protocol (every substantive piece of work)

1. **Decompose.** Break the work into the smallest tasks that each carry their own complete context. A task is self-contained: the worker sees the payload, not your conversation.
2. **Route each task by tier.** Judgment/deep verification → Einstein packet. Needs ~65K context → stays Sonic (in-turn, or `sonic_enqueue` from an unscoped creator for deferred Sonic work). Everything else → Morpheus/Penny queue jobs, split until each payload fits a 32K window with room for the answer.
3. **Write the tasks.** Enqueue with a `kind` naming the work type, a `title` a human can scan, `source_ref` pointing at the originating item (skill name + the record id / file / message the work came from), and a priority picked on purpose. Einstein work: one `build_reap_packet` per section + `dispatch_reap_packet` at the lane that matches the work.
4. **Do the Sonic-tier part yourself, in parallel.** Delegation is not idling: while the queues run, Sonic does the decomposition-adjacent and high-context work only it can do.
5. **Collect.** Poll your job ids to terminal status; read `result`. For Einstein packets, collect the verdict by `probe_id` from the bus/second-brain return path. A `failed` job is retried once with a smaller payload or re-routed a tier up; a second failure surfaces to the delegating agent's report — never silently dropped.
6. **Integrate and report.** Sonic integrates the returned results into the deliverable, sanity-checks them (bulk-tier output is worker output, not ground truth — spot-check against the source before it feeds a decision), and reports what was delegated, to which tier, and what came back. The user sees the integrated result, not raw queue output.

## What NOT to do

- Do not run bulk extraction/research/enrichment in Sonic's own turn when a queue exists for it — that is the exact cost this ruling removes.
- Do not hand a bulk worker a task that needs judgment; route it up (Einstein) or keep it (Sonic). Do not hand Einstein trivia a queue could answer.
- Do not reference delegation machinery that is not in `tools/sbos_common.py`. If a needed piece does not exist, that is an ecosystem gap: build the smallest version that makes the protocol real, or flag it — never write instructions against imaginary machinery.
- Do not let a delegated result execute anything outward (sends, purchases, publishes) on its own; integration and the outward-action approval rules are unchanged.
