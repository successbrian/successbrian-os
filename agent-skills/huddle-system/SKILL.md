---
name: huddle-system
description: Multi-round persisted VP deliberation with DB-backed sessions, decisions, tasks, and cross-agent knowledge sharing.
version: 2.0.0
author: Altair
tags: [huddle, system, python, cli, postgres, persisted]
category: systems
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle System v2

Use for serious one-on-one deliberative huddles between agents, including multi-round research, investigation, decisions, tasks, and knowledge sharing.

## Scripts

- `scripts/run_huddle.py` — real persisted huddle runner against `ecosystem_central`

## Schema

Uses these tables in `ecosystem_central`:
- `public.huddle_sessions`
- `public.huddle_messages`
- `public.huddle_agreements`
- `public.huddle_tasks`
- `public.agent_messages`
- `public.huddle_vps`

## Usage

```bash
python3 scripts/run_huddle.py start <left_agent> <right_agent> --focus "<focus>" --summary "<summary>" --left-goal "<goal>" --right-goal "<goal>" --rounds 3
python3 scripts/run_huddle.py resume <session_id>
python3 scripts/run_huddle.py messages <session_id>
```

## Behavior

- Loads each agent’s `SOUL.md` and `MEMORY.md` into context.
- Runs N rounds of structured exchange.
- Parses lines prefixed with `DECISION:` and `TASK:` into durable DB records.
- Sends cross-agent knowledge messages via `agent_messages`.
- Resume a session to continue or inspect prior rounds.

## Huddle Contract

- Outcomes must be decisions, tasks, or shared knowledge.
- If research is needed, do it before or during turns and summarize evidence in the message.
- Use this for anything that benefits both agents beyond a single stateless query.
