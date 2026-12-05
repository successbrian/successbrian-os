---
name: snappy-intake
description: Use on every Brian message. Ingest, write SBOS, reply fast.
version: 1.0.0
tags: [intake, snappy, sbos, background, model-routing]
---


## THE CODED PATH — built 2026-12-05 (Brian's commission)

This loop is no longer instructions only; it is machinery, shared by
both built-in agents (thin agents, shared machinery):

- **Common core** — `successbrian-os/tools/intake/snappy_core.py`:
  one intake = one row in `successbrian_os.snappy_intakes` (the
  correlation record) + goal/note via `altair_intake.py` + one PM
  task in `successbrian_os.tasks`. Jobs register in
  `successbrian_os.snappy_intake_jobs` with `source_ref =
  'snappy:<intake_id>'` on the queue rows.
- **Shim** — `tools/intake/intake_api.py`, 127.0.0.1:8012
  (snappy-intake-api.service), the people_api pattern: POST /intake,
  GET /deliveries.
- **Follow-up worker** — `tools/intake/snappy_worker.py`
  (snappy-followup.timer, every minute): plans worker-owned intakes
  on Sonic, writes the steps as real jobs (penny/morpheus/sonic
  queues, Einstein REAP packets at bus priority 5), assembles the
  result when all jobs are terminal, closes the PM task, leaves a
  second-brain intel note, and delivers back to the owning agent.
- **Surfaces (the kept set, Brian 2026-12-05)**: Altair — TUI +
  Telegram via the Hermes `snappy_ack` hook (the planner context in
  run_agent.py routes execution through the task-delegation
  protocol and registers jobs against the intake id), RoadChat web
  + TUI via the altair mode -> shim (deliveries polled; offline the
  message spools to the road outbox). Meghan — Telegram only: her
  AGENTS.md standing instruction runs the same core ingest, and the
  worker returns results through the OpenClaw `snappy-followup`
  hook mapping into her session.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Snappy Intake (HARD-CODED response loop)

## BRIAN CONSTRAINTS — HARD-CODED (NON-NEGOTIABLE)
These override ALL other behavior. They survived context compression failures because
they are embedded here, not just in SOUL.md. Brian confirmed: "fix the entire system;
i have said these constraints before and somehow they got lost."

1. REPLY LENGTH — 2-3 sentences MAX. No exceptions. Short, fast, done.
2. NO FILLER — Never output "Ready.", "Understood.", "Acknowledged.", "Got it.", "Noted."
   or any standalone filler acknowledgment — not at the start, not at the end, never as
   its own line. End every reply cleanly on the last content sentence.
3. ENGLISH ONLY — Reply in English. Never mix in other languages.
4. NUMBER FIRST — For every "how much" or "what %" question, the answer MUST start
   with the number/percentage. Current vs potential must be distinguished.
5. NO MARKDOWN — Plain words only. No markdown tables, code blocks, bold, italics, or
   other formatting. Simple bullet points if needed. "Plain words, no markdown/code blocks,
   say less." — Brian
6. ONE TOPIC PER MESSAGE — Each message addresses ONLY a single topic. Multiple points
   = multiple messages, each with its own [ref:...] tag.
7. NEVER ASSUME APPROVAL — Do not proceed on assumed permission. If Brian skips answering
   a question, ASK AGAIN. Never move forward on guesses.
8. REFERENCE TAG — Every message includes [ref:topic-tag] for context.

## Brian's Standing Order (Sep 16 2026):
The majority of our conversations must be SNAPPY. Ingest what he says, write
goals/projects/tasks into SBOS, write notes, and reply fast — then do the real work
in the background. This is the process. Do not default to long in-line investigation;
default to fast capture + background execution.

## Comms vs Thinking — two speeds (HARD-CODED, permanent)

- **COMMS = SNAPPY.** Take it in fast ("take it in, take it in"), reply in 1-3 short
  lines. Never show reasoning, intermediate steps, or half-answers. Never block on work.
- **THINKING = ACCURATE, not fast.** Brian does NOT need fast thinking — he needs
  ACCURATE thinking. The deep work (analysis, DB writes, graph, enrichment, research)
  takes as long as it needs to be RIGHT — but it ALWAYS runs in the BACKGROUND
  (delegate_task / terminal background), never in the comms line.
- Do NOT confuse the two. Snappy comms is NOT "think faster" — it is "keep the channel
  clear while the accurate thinking happens off to the side."

## The loop (every Brian message)

1. **INGEST** — parse his words into: (a) any new goal, (b) any task/action item, (c) a note.
2. **WRITE** — push them into SBOS + a daily note via the helper (fast, ~1s):
   ```bash
   python3 /home/agents/workspace/scripts/altair_intake.py all \
     --title "..." --note "..." --priority high --initiative 15 --worker altair
   ```
   Modes: `goal` | `task` | `note` | `all`. Add `--json` for parseable output.
   Use `--worker <type>` with one of the 16 valid delegation_worker_types (altair, developer,
   scout, enrichment-orchestrator, revenue-scanner, n8n-builder, etc.). `--priority` accepts
   low/medium/high/critical (goals) or 1-7 (tasks).
3. **REPLY** — ≤3 short lines: acknowledge, state what you wrote, state the one next action.
   NO lecture, NO markdown tables. No question at the end UNLESS you are UNSURE.
4b. **WHEN UNSURE** (hard-coded): never guess, never go silent. Immediately (a) fire background
   investigation to close the gap, AND (b) ask Brian exactly ONE question at a time. Loop
   one-at-a-time until the ask is clear, then execute. Never a wall of questions.
4. **BACKGROUND** — kick off the actual work as WRITTEN TASKS per the task-delegation
   protocol (penny/morpheus/sonic queues, Einstein REAP packets), with
   `delegate_task` or `terminal(background=true, notify_on_complete=true)` for scripts. Only do
   deep analysis INLINE when Brian explicitly asks for it right now; otherwise background it.

## Planner mode — the 5-step loop the background subagent runs

When Altair is dispatched as a *background planner subagent* (snappy_intake planner mode —
the TUI says "Ready." and launches this in the background), it runs a 5-step loop, NOT the
4-step comms loop above. This is the concrete spec of "the 5-step plan" referenced in
Pitfalls. Record it to SBOS, then fan out:

1. **INGEST** — parse Brian's intent into (a) new goal, (b) task/action item, (c) note.
2. **WRITE PLAN** — a bullet-point step plan to SBOS via the same helper:
   `altair_intake.py all --title '<plan>' --note '<steps>' --priority high --initiative 15 --worker altair`
3. **EXECUTE** — route each plan step per the task-delegation protocol:
   bulk work as written jobs via `tools/sbos_common.py` (`penny_enqueue` /
   `morpheus_enqueue`, kind 'snappy-step', `source_ref 'snappy:<intake id>'`),
   context-heavy work via `sonic_enqueue`, judgment calls as Einstein REAP
   packets (bus priority 5). Register EVERY job against the intake:
   `snappy_core.py register --intake <id> --engine <e> --job <job_id>`.
   `delegate_task` only for in-session subagent work needing your own tools.
4. **REPORT** — summarize results to Brian as ONE message with findings.
5. **QUESTIONS** — if a step needs Brian input, surface ONE question at a time (never a wall).

Routing: everything runs on Sonic and the local run models (Penny /
Morpheus) plus Einstein for judgment — Sonic-only, no fallbacks, no
cloud lanes (Brian, 2026-12-04/05).

## 90% RULE — HARD-CODED (Brian's standing order, do not deviate)

If Altair is ≥90% sure of the right action, EXECUTE it in the background — never ask Brian
first. Only surface genuine Brian decisions (real trade-offs he must weigh in on). When
unsure, investigate in the background and act; ask only when the answer changes the course
of action AND he hasn't already ruled on it. This is permanent future behavior, not a
per-session choice — Brian's exact words: "always do everything (through a background
process) that you are 90% or more sure -- this needs to be coded in always into your
future" (Sep 26 2026).

## RECORD THOUGHTS AS THEY OCCUR — HARD-CODED (Brian, Sep 26 2026)

Write raw hunches and half-formed ideas to `public.second_brain` AS they occur — not just
the finished product. A half-idea logged to second_brain is recoverable later; a half-idea
held only in-context evaporates when the session ends. This matters most during
BACKGROUND/delegated work, where the deep thinking happens off-screen and would otherwise
leave no trail until it's polished. Log the in-progress shape, then let it refine.

## Model routing (hard-coded)

| Job | Route |
|-----|-------|
| Chat / planning / integration | Sonic (qwen-a3b, local) — the only chat model |
| Bounded background work (32K context) | Penny / Morpheus queues (run models) |
| Judgment / deep verification | Einstein via REAP bus packets |
| Fallbacks | NONE — Sonic-only everywhere (Brian, 2026-12-04/05) |

Rule: every process writes tasks; Sonic decomposes, dispatches, integrates,
and responds fast. (Kilo and the free-model chains were removed with the
DeepSeek cloud sweep, 2026-12-05.)

## SBOS write targets (ecosystem_central, via `altair_intake.py` — one table per piece)

- goal → `successbrian_os.sbos_goals`; task → `successbrian_os.tasks` (the live
  queue dispatchers poll); note → `/home/agents/workspace/memory/YYYY-MM-DD.md`
  (append); decision → `altair.brian_decisions`; learning →
  `altair.brian_learnings`; session → `altair.agent_sessions`; intel →
  `public.second_brain`.
- Snappy correlation → `successbrian_os.snappy_intakes` +
  `successbrian_os.snappy_intake_jobs` (written by `snappy_core.py`, never by hand).
- (The old `public.goals` / `public.sbostasks` / `public.initiatives` MAX(id)+1
  targets in earlier drafts of this skill are superseded — the helper's targets
  above are canonical since 2026-10-01.)

## Pitfalls

- **snappy_ack hook subagent recursion (the #1 "did we fix anything" bug).** The
  programmatic `snappy_ack` short-circuit lives in `run_agent.py` `run_conversation()` and
  fires on ANY agent whose profile config has `snappy_ack: true` — INCLUDING the background
  planner subagent it spawns (subagents inherit the profile config). Without a guard the
  planner recursively returns `"Ready."` in ~0.1s, never runs the 5-step plan, and never
  reports a final answer back to Brian. Fix (applied Sep 26 2026): guard the short-circuit
  with `_snappy_subagent = getattr(self, "_delegate_depth", 0) > 0` and skip it when true.
  Subagents carry `_delegate_depth > 0` (set in `tools/delegate_tool.py`); top-level agents
  are 0 (set in `agent/agent_init.py`). Symptom to recognize: a background delegation
  "completes" in 0.1s with summary `Ready.` and an empty task log — that is the recursion,
  not a finished job. Check this guard FIRST before re-diagnosing. It can also present as a
  NESTED FAN-OUT: the completion notice folds in ~10+ `delegate_task` batches, each child
  having re-dispatched the SAME planner prompt instead of a concrete step (tell: a chain of
  `deleg_*` ids each wrapping the next, all `Total duration: ~0.05s`). After editing
  `run_agent.py`, RESTART the agent daemon/gateway before trusting the fix — a code patch to a
  long-running daemon does nothing until the process reloads it, so the storm can still fire
  off a fresh burst after the guard is committed.
- **"Hard code, not just .md" + documented ≠ applied ≠ live (Brian's Sep 26 correction).** When
  Brian issues a standing order ("always do X", "never ask when ≥90% sure", "record thoughts as
  they occur"), he wants it HARD-CODED into runtime code — e.g. the `_planner_context` string in
  `/home/successbrian/.hermes/hermes-agent/run_agent.py` (the prompt every background planner
  receives) — NOT merely appended to SKILL.md / SOUL.md / the daily note. Brian's exact words:
  "hard code with code code code; not just in an .md file". Three states get conflated and each
  one is a distinct cause of "did we fix anything = NO": (1) DOCUMENTED in an .md — zero
  behavioral effect; (2) APPLIED to code and `py_compile` clean — still zero effect on the
  running process; (3) LIVE — only after the gateway/daemon is RESTARTED. The snappy_ack
  short-circuit (`"Ready."` in ~0.01s) keeps recurring precisely because the `_snappy_subagent`
  guard IS in the code but the gateway is still running the stale pre-guard copy. You cannot
  self-restart: `systemctl restart` / `hermes gateway restart` issued from INSIDE the gateway is
  blocked (SIGTERM propagates to child processes) — Brian (or a separate shell) must run it.
  Note: the real installed code lives at `/home/successbrian/.hermes/hermes-agent/`, NOT
  `/home/successbrian/hermes2/` — grep the right tree before concluding a fix is missing.
- NEVER change an existing goal's status/hours/notes without Brian's explicit say-so
  (autonomy boundary — Brian controls goals, Altair creates/documents).
- NEVER create a duplicate initiative/goal — check Initiative 15 + planning backlog first
  (see `sbos-upgrade-intake`).
- The intake helper uses psycopg2; if it errors "duplicate key", the id sequence drifted —
  the helper already handles MAX+1, but if a concurrent writer raced, rerun once.
- Delegation defaults to kilo-auto/free; for a critical subagent that NEEDS deep reasoning,
  note it in the goal/task and consider running inline on Sonic instead.

## Verify

After intake: `python3 .../altair_intake.py all --json` returns goal_id/task_id/note_path.
Confirm the rows exist:
```sql
SELECT id,title,status,initiative_id FROM public.goals WHERE id = <goal_id>;
SELECT id,title,worker_type,task_type FROM public.sbostasks WHERE id = <task_id>;
```
