---
name: workflow-hardening
description: Use when Brian wants a recurring workflow hard-coded.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Workflow Hardening — Code-Enforce, Don't Prompt-Enforce

## Trigger

Use when Brian:
- Says "permanently code this" / "hard code this" / "bake this into SBOS"
- Expresses a recurring manual workflow he's tired of (note→delegate, manual Gemini loop, awareness tracking)
- Corrects a mistake with "never do this again"
- Wants Altair to "work all day" / "be more autonomous"

## Core principle

Brian's highest-leverage move is turning his operating loop and corrections into CODE, not memory. Memory captures "who Brian is and what state we're in"; code captures "how we do this task, enforced." Every recurring manual step is a bug waiting to be codified. When he asks for a workflow to be permanent, the deliverable is a working artifact, not a promise to remember.

## The recipe (5 steps)

1. **Tool** — a small CLI script in `/home/successbrian/scripts/`. Follow existing style: psycopg2 + `~/.pgpass` (connect host/dbname/user, no password), under ~60 lines, idempotent, prints a one-line confirmation.
2. **Schedule** — if recurring, register a cron. For pure-script jobs use `no_agent=True` + `script` (copy the script to `~/.hermes/scripts/` first, register with just the filename, `deliver='local'`). For reasoning jobs, keep an LLM agent.
3. **Enforce** — if it's a RULE, add a DB constraint/trigger where possible (e.g. the pg_trgm duplicate-intake triggers), not just a prompt.
4. **Skill** — document the workflow + pitfalls in the governing skill (or create one).
5. **Memory pointer** — one line so the next session knows the tool exists and defaults to it.

## Verified examples (Sep 2026)

- note → delegate → snappy → `sbos_note.py` + `sbos_dispatcher.py` (15-min cron) + `altair.scratchpad`
- Manual Gemini loop → `gemini_prompt.py` + `gemini_ingest.py` + `gemini-manual-loop` skill (NEVER hit API)
- Awareness ledger → `brian_share.py` + `brian_ack.py` + `altair.brian_learnings` (unshared→acknowledged)
- "Work all day" → `goal_progression.py` (30-min cron, advances `public.goals` honestly, skips judgment)
- "Never price from memory" → `price_check.py`
- "Never duplicate initiatives" → pg_trgm triggers on `public.initiatives`/`public.goals`

## Key distinctions (learned this session)

- **Reactive vs proactive workers**: reactive (dispatcher) waits for Brian's input and idles when he's not typing; proactive (`goal_progression`) pulls from the goal graph (~1800 goals) and works regardless. For "work all day", build PROACTIVE workers that pull from the goal graph — the goal graph is the endless queue. Brian caught this: "something running every 15 minutes is going to run and dispatch nothing if I'm not typing."
- **Machine knowledge ≠ Brian knowledge**: the ecosystem's `second_brain` is machine knowledge; Brian's actual awareness is separate. Route insights needing Brian's awareness through `brian_learnings` and never treat them as his buy-in until he acknowledges. He caught this: "the ecosystem is doing too much thinking Brian is aware when Brian really isn't aware of much."
- **Siblings don't share properties**: in Brian's world graph, Crew 2 and Idemia are independent nodes sharing ONLY the "employment/income" parent. A constraint on one never transfers to the other (see `brian-schedule-check` skill).

## Pitfalls

- Don't hit a vendor API when Brian uses the web version (Gemini = manual copy-paste ONLY; he does NOT buy the API).
- Don't register a cron until the script is built AND verified against live.
- Don't fake progress in a worker — skip what isn't verifiable, log "needs judgment".
- Don't mass-update production data (e.g. `progress_pct`) — small honest increments only.
- Respect the autonomy boundary: a worker advances work, but does NOT auto-close goals or auto-merge duplicates without Brian's call.

## Related

- `brian-schedule-check` — schedule + Crew2/Idemia distinction (user-owned; recommend `hermes curator adopt` if you need to edit it)
- `sbos-upgrade-intake` — integrate, never duplicate (with DB triggers)
- `gemini-manual-loop` — the manual loop, never the API
- `autonomous-worker-architecture` — building SBOS workers
