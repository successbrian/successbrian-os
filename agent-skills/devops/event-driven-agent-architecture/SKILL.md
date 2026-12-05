---
name: event-driven-agent-architecture
description: Use when building an event-driven decision agent.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Event-Driven Agent Architecture

How to build a decision/orchestrator agent (a "CEO", orchestrator, or dispatcher)
in the SuccessBrian ecosystem. The recurring failure mode is a `while True:
sleep(60)` poll loop that wakes ~1,440×/day, finds nothing, and spams boilerplate
(or worse, a self-referential refusal loop). The correct shape is event-driven.

## Core principle (Brian's rules, Sep 2026)

A decision agent wakes when there is something to decide, decides once, writes
back, and sleeps. It does NOT poll on a timer. A 60s loop is a MONITORING
cadence, not a DECISION cadence.

Brian's exact steering when Altair built this wrong, three times in one session:
1. **"real actual fix, not just a patch"** → when the surface symptom is noise in
   the output, dig to the ROOT CAUSE (idle spam, refusal loop, missing producers);
   don't just re-route the noise to a new sink.
2. **"it shouldn't have to run every 60 seconds. is she seriously making decisions
   that often?"** → event-driven, not poll-driven.
3. **"she should be an OpenClaw agent"** → use the OpenClaw agent form (identity +
   memory + sessions), NOT a bare Python script under systemd.

## The two correct forms

1. **Event-driven wake.** The agent sleeps until intelligence arrives.
   - PostgreSQL: a trigger on the intel queue fires `pg_notify('channel')` on
     INSERT; the agent `LISTEN`s and does one decision pass per notification.
     Block with `select.select([conn], [], [], timeout)`; a timeout is a heartbeat
     ping, never a model call.
   - OpenClaw: `hooks.mappings` with `"action": "wake"` wakes an agent on an
     HTTP POST to `/hooks/<path>`.

2. **OpenClaw agent form** (this ecosystem's convention for a persistent agent):
   - `agentDir/IDENTITY.md` (the SOUL) + `models.json` + `memory/`.
   - Defined in `openclaw.json` → `agents.list` (id, name, agentDir, model, workspace).
   - Deep-thought agents use `model: "sonic/qwen-a3b"` (Brian's routing:
     Sonic = deep thought). See the OpenClaw-vs-Hermes split in
     `meghan-ceo-dream-cycle`.

## The durable intel contract

`intel_buffer` (PostgreSQL) is the queue that decouples producers from the
decision agent:
- producers `INSERT` intel (`target_agent` = the agent's id or `all`).
- the agent reads unacked rows, decides, writes back (`source_agent` = its id,
  `category` = decision), then acks the inputs.
- consumers (SBOS `action_items`, fleet) read its decisions.

Keep this table the contract even when the wake mechanism changes (trigger →
LISTEN/NOTIFY now; could be a trigger → bridge → OpenClaw hook later).

## Pitfalls

- **OpenClaw gateway regenerates agent-level `models.json` on restart.** Bind the
  model in `openclaw.json` `agents.list[*].model`, not the agent's `models.json` —
  your `models.json` edits get overwritten. Validate `openclaw.json` after edits
  with `python3 -c "import json;json.load(open('.../openclaw.json'))"`.
- **Self-referential prompts trigger LLM safety refusals.** A prompt like "What
  does <AgentName> know about ...?" is read as a third-party disclosure probe and
  safety-trained models refuse it (looping millions of times). Use neutral
  retrieval queries: "Summarize recent fleet status, open issues, pending decisions."
- **Idle cycles must skip the model entirely.** Without an `idle_skip` guard, an
  orchestrator queries its model every cycle with zero input and writes
  "no decisions required" ~1440×/day. Guard: `idle_skip = not pending and not <other_inputs>`.
- **Two duplicate orchestrators = double noise.** Consolidate to one process.
- **Filtering "genuine decision" vs "noise" leaks through substring verb matching.**
  Match verbs with word boundaries; treat line-start negation ("No tasks to
  dispatch") as idle; scope to DECISIONS/DIRECTIVES sections only; never fall back
  to full content. (Full detail in the `meghan-ceo-dream-cycle` skill.)

## See also

- `references/meghan-ceo-event-driven-rebuild.md` — the Sep 2026 case study
  (Meghan: refusal-loop + blind + 60s-poll → event-driven OpenClaw agent).
- `meghan-ceo-dream-cycle` — the overnight strategic-review cycle (separate,
  slower cadence, still the right pattern for "CEO thinks about patterns").
