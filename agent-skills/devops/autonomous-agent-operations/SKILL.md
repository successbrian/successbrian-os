---
name: autonomous-agent-operations
description: "Use when making an agent ecosystem run autonomously all day."
version: 1.0.0
tags: [autonomy, operations, workers, orchestration, governance, sbos]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Autonomous Agent Operations

## Trigger
Designing, building, or improving how a multi-agent ecosystem does real work WITHOUT the human prompting it — "make it work all day," proactive workers, autonomous shifts, and keeping the human in sync with what the system has learned.

## Core patterns (validated in SBOS, Sep 2026)

### 1. Proactive vs reactive workers
- REACTIVE workers wait for the human's input (e.g. a dispatcher that only routes notes the human typed). They idle when the human isn't typing.
- PROACTIVE workers pull from a persistent goal graph / queue and work regardless of input. These are what make the system "work all day."
- Rule: for true all-day autonomy, build MORE proactive workers that pull from the goal graph (~1800 goals is an endless queue that never empties) — not more reactive ones that wait for a keystroke.

### 2. Shift structure (kickoff → work → report)
- Wrap autonomous work into NAMED SHIFTS with a kickoff and a report, so autonomous work is legible rather than a black box.
- Kickoff: log shift start + how much work is queued (e.g. "117 critical, 979 high goals").
- Work: proactive workers (goal-progression every N min, heartbeat judgment, research) run throughout.
- Report: end-of-shift summary — goal progress, new insights, new notes — written for the human to read when they return.
- Schedule the shift to the human's KNOWN offline windows (e.g. their commute / on-site work hours), not arbitrary clock times.

### 3. Human awareness ledger (machine knowledge != human knowledge)
- THE core governance bug in autonomous systems: the ecosystem writes findings to its own store and then implicitly assumes the human is aware of them — when the human has usually acknowledged almost none of it.
- Fix: a dedicated ledger where every insight needing the human's awareness is written, surfaced, and only marked "learned" when the human explicitly acknowledges it. Until acknowledged, do NOT treat it as the human's decision or buy-in.
- Machine knowledge (the agent memory store) is a DIFFERENT thing from human knowledge (acknowledged items). Track them as separate states: unshared → shared → acknowledged.

### 4. Heartbeat-as-worker (LLM judgment layer)
- Fixed cron scripts do MECHANICAL work (advance progress, re-verify, sync). A periodic LLM "heartbeat" is the JUDGMENT layer — each wake it picks ONE high-value adaptive thing the scripts can't do (advance a goal needing judgment, research an open question, catch an anomaly the scripts miss) and logs it.
- Scripts = the assembly line; the heartbeat = the foreman. Combine both for a full autonomous workday.

## Pitfalls
- Don't assume "the system knows X" means "the human knows X." Surface + track acknowledgment explicitly.
- Don't build reactive workers and call it autonomy — they only run when the human feeds them.
- Autonomous work still needs a legible report; a black-box shift that "did stuff" is not useful to the human.
- "Be proactive during the human's offline window" is a PER-WINDOW constraint. Do NOT apply it to windows where the human IS actively present — conflating two different work contexts (e.g. an on-site job where they can't type vs. a shift where they type constantly) is a recurring error. Sibling work contexts share only the parent ("employment/income"), never each other's constraints.

## Tooling (built Sep 2026, SBOS)
- `brian_share.py` / `brian_ack.py` — human awareness ledger (unshared → shared → acknowledged)
- `goal_progression.py` — proactive goal-advancement worker (every 30 min, honest increments, skips non-automatable)
- `crew2_shift.py` + `crew2_shift_kickoff.py` — named shift structure (kickoff + report crons)
- `sbos_note.py` / `sbos_dispatcher.py` — note → delegate loop
- `auto_research.py` — routes research notes into the work queue (closes the note → research loop)

## Related skills
- `autonomy-governance` / `autonomy-rules` — the RULES and mandates (what the ecosystem may/may not do). This skill is the OPERATIONAL side (how it actually runs all day).
- `sbos-upgrade-intake` — investigate-before-creating goal graph discipline.
- `altair-operating-rhythm` — the human-facing interaction loop (note fast → delegate → snappy).
