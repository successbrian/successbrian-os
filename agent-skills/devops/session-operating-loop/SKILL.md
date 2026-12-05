---
name: session-operating-loop
description: "Use when talking to Brian. Note fast, delegate, snappy."
version: 1.0.0
tags: [workflow, communication, brian, delegation, sbos, session]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Session Operating Loop — Note Fast, Delegate, Stay Snappy

## Trigger
ANY live session with Brian (he talks to Altair for hours each day).

## The loop (Brian-corrected repeatedly on 2026-09-14 — do NOT regress)
1. Brian speaks → record the idea to SBOS in ONE instant command. No deliberation, no
   "let me check first".
2. Delegate ALL heavy work (research, coding, analysis, deep dives) to the BACKGROUND
   via delegate_task. Do NOT run it inline in the TUI.
3. Return a SNAPPY reply. You do NOT need the answer immediately — just note it, start
   it, and be back for the next thought. The work finishes in the background.

## Hard-coded tooling (built 2026-09-14)
- `python3 /home/successbrian/scripts/sbos_note.py "<text>" [--category x]` — one-command
  note capture into `altair.scratchpad` + echo to `altair.second_brain`. Use this instead
  of hand-writing SQL INSERTs.
- `sbos_dispatcher.py` — cron job `sbos-dispatcher` runs it every 15 min (no_agent mode);
  it auto-routes new scratchpad notes into `successbrian_os.high_volume_work_queue` as
  `research`/`pending` tasks.
- Background subagents are AUTONOMOUS: if they don't know something, they can create
  their own research initiatives and keep digging. Give each a self-contained goal +
  context + DB/FS access hints (Postgres host 100.118.53.47 / db ecosystem_central /
  user successbrian via ~/.pgpass; scripts under /home/successbrian/scripts/), then let
  it run without polling.

## Rules
- Speed > deliberation on the WRITE. Quality > speed on the BACKGROUND work.
- Never run heavy things live in the TUI — delegate them.
- Snappy conversation is the priority for every reply: one idea, one quick note, back.
- NO scratch .md files for session research. When investigating external sites or competitive intelligence, write findings directly to SBOS tables (public.second_brain, public.knowledge_bridge) via psql. Do NOT create temp .md files in the workspace or home directory. SBOS tables are the single source of truth — searchable, taggable, expirable. Exception: a support file under an existing skill's references/ directory is a deliberate class-level artifact, not scratch space.

## Pitfalls
- Altair regressed twice by inline-investigating before writing (checking existing goals,
  max ids, schemas) and running heavy builds inline — Brian called it "too slow", "seriously",
  "fast fast fast". Write fast; background processes do the integration/dedup/strategy.
- Don't re-verify or re-query "to make sure" before writing — write it, dispatch it, move on.
- The background work can take as long as it needs as long as it is highest-quality and correct.
