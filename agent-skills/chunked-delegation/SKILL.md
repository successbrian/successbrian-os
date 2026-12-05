---
name: chunked-delegation
description: "Hard task? Run lane_orchestrate.py: Sonic-35B breaks the goal into chunks, Penny (7B) executes them in parallel, Sonic reviews each and synthesizes. One call, fully coded."
version: 2.2.0
author: Spencer
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [delegation, orchestration, sonic, penny, parallel]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Chunked Delegation

For hard/complex tasks that need deep reasoning **and** parallel execution, don't hand-roll the plan-then-fanout pattern. It's coded:

```bash
~/bin/lane_orchestrate.py "goal" ["shared context"]
```

## What it does (all in code, not prompts)

1. **PLAN** — Sonic-35B (:11439) breaks the goal into 2–5 independent, self-contained chunks (JSON)
2. **EXECUTE** — Penny (7B, :11438) runs the chunks in parallel (up to 4 workers)
3. **REVIEW** — Sonic-35B reads each Penny result, marks complete or requests rework (max 2 rework rounds)
4. **ESCALATE** — Penny does what it can; a chunk that fails review twice escalates to Sonic-35B, which completes it directly (per Brian: "too big, it leaves it for a bigger model")
5. **SYNTHESIZE** — Sonic-35B combines reviewed results into the final answer

Output is JSON: `{goal, planner, plan, chunk_results, final_answer, errors, elapsed_s}`.

Lane events stream to `~/.hermes/profiles/altair/lanes/events.jsonl` — watch live with `~/bin/lane_view.py --follow`.

## Planner

Sonic-35B (:11439) handles planning, review, and synthesis. GLM-5.3 was dropped from k11-alpha on 2026-09-27 (0.19 tok/s, too slow).

## When to use

- The task is too complex for a single model pass
- The task splits naturally into independent sub-problems
- You want strong planning with fast parallel execution

## When NOT to use

- Simple tasks (just do them directly on Morpheus)
- Tasks needing tools/file access per chunk (Penny chunks are pure LLM calls — no tools; keep tool-needing work in your own context and pass results as `context`)
- Anything needing cloud models (fully local: Sonic :11439, Penny :11438)

## Timing

Sonic-35B runs on the 780M Vulkan backend (much faster than the old CPU-only 150B) — re-measure planning/review/synthesis timing; expect well under the old 5–15 minutes. Penny chunks take seconds. Run it in the background and keep working.

## Smoke test

```bash
~/bin/lane_orchestrate.py --test
```
