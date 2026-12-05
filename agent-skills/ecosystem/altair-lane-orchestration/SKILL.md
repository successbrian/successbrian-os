---
name: altair-lane-orchestration
description: "Altair goal-queue lane pipeline (Sonic/Morpheus/Penny)."
version: 1.0.0
author: altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [orchestration, sonic, morpheus, penny, lanes, goal-queue, snappy]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Altair Lane Orchestration

How Altair turns a Brian prompt (or any goal) into a parallel multi-model pipeline and a spoken answer. Full flow: **ingest → Sonic plan → Morpheus+Penny execute → Morpheus review → Sonic synthesize → Morpheus respond**.

## Model endpoints (source of truth)

| Role | Model | Endpoint | Notes |
|------|-------|----------|-------|
| Planner + Synthesizer | Sonic-35B (`Qwen3.6-35B-A3B Q6_K`, service `qwen-a3b`) | :11439 | llama-server on 780M iGPU Vulkan |
| Worker + Reviewer + Responder | Morpheus-14B (`Qwen2.5-14B-Instruct`) | :11437 | llama.cpp Vulkan on 780M iGPU; harder chunks + review + final phrasing |
| Worker | Penny-7B (`Qwen2.5-7B-Instruct`) | :11438 | llama.cpp Vulkan on 780M iGPU; simple/mechanical chunks |

These are systemd services: `morpheus.service`, `penny.service`, `qwen-a3b.service`. GLM-5.3 was dropped 2026-09-27 (0.19 tok/s).

## Files in ~/bin

- `lane_orchestrate.py` — `Orchestrator`, `chat()`, `run_penny_chunk`/`run_morpheus_chunk`/`run_chunk` (dispatch by `chunk["model"]`), `respond_to_brian`, `execute_and_review`
- `altair_goal_loop.py` — 24/7 loop (`altair-goal-loop.service`): reads `goal-queue/queue.jsonl`, runs the pipeline, writes `goal-queue/results/` + `lanes/response.md`
- `lane_view.py` — working pane (3 lanes: planner / morpheus / penny) from `lanes/events.jsonl`
- `altair_cockpit.py` — response pane (Morpheus's answer) + working pane; `--once` or follow mode
- `goal_add.py` — intake: appends `queue.jsonl` AND writes SBOS + PostgreSQL (via `altair_intake.py`)
- `altair_briefing.py` / `routine.py` — Morpheus chat/briefing routines

## Pipeline (per goal)

1. **PLAN** — Sonic-35B breaks goal into 2–5 chunks, each tagged `model: "penny" | "morpheus"` (invalid/missing → coerced to `penny`)
2. **EXECUTE** — parallel; `run_chunk` dispatches each chunk to its lane
3. **REVIEW** — Morpheus-14B reads each result, complete or rework (≤2 rounds)
4. **ESCALATE** — chunk failing review twice → Sonic-35B completes directly (rare)
5. **SYNTHESIZE** — Sonic-35B aggregates into a structured answer; **returns a tuple `(final, not_ok)`**
6. **RESPOND** — Morpheus-14B phrases the answer to Brian → `lanes/response.md`

**Sonic-35B makes exactly two calls per goal (plan + synthesize).** Review/rework/respond run on the free local models. (429-fix history: the old design made ~15–25 DeepSeek calls/goal and died on Colibri rate limits.)

## Pitfalls

- **`queue.jsonl` statuses**: the loop only picks up `pending`. `blocked` and stale `in_progress` goals are ORPHANED — never retried automatically. After a code fix, reset `blocked`→`pending` (or re-add) to retry.
- **Restart to pick up code changes**: `lane_orchestrate.py` is imported by the running `altair-goal-loop.service`. `systemctl restart altair-goal-loop.service` or edits won't take effect.
- **`orch.synthesize()` returns a tuple** `(final_text, not_ok)` — unpack it; treating it as a string writes a tuple repr into results.
- **Sonic-35B runs on the 780M Vulkan backend** — the old DeepSeek-150B was CPU-bound (~0.66 tok/s, ~10 min for plan+synthesize). The "snappy" ceiling is lifted; re-measure plan/synthesize latency against the old ~10 min.
- **Long terminal sleeps trip the safety guard** — poll with short sleeps (≤30s) or run a background watcher with `notify_on_complete`, don't `sleep 90` in foreground.

## Verification

These `~/bin` scripts have no canonical test suite. Verify with:
1. `python3 -m py_compile lane_orchestrate.py lane_view.py altair_goal_loop.py goal_add.py altair_cockpit.py`
2. A behavior probe that monkeypatches `lane_orchestrate.chat` + `emit` (the network/IO calls) and asserts `run_chunk` dispatch, `plan()` model extraction, `review_chunk` Morpheus URL, and `respond_to_brian` fallback — without hitting the endpoints.

See `references/architecture-map.md` for the full endpoint/file/queue reference and the 2026-09-28 fix narrative.
