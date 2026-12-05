---
name: awareness-ledger
description: Track what Brian has acknowledged vs what agents know.
version: 1.0.0
tags: [governance, knowledge, brian, human-in-the-loop, second-brain]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Awareness Ledger — Machine Knowledge vs Brian Knowledge

## The problem (Brian caught this directly, Sep 2026)
The ecosystem writes findings to `altair.second_brain` (machine knowledge) and then
implicitly assumes Brian is aware of them. But Brian has acknowledged almost none of it.
Conflating "the agents know it" with "Brian knows it" is a governance bug — it lets the
system act on Brian's behalf without his actual buy-in. Brian's words: "the ecosystem is
doing too much thinking Brian is aware when Brian really isn't aware of much of anything."

## The rule
Machine knowledge != Brian knowledge. Every insight/idea that needs BRIAN's awareness
(not just the machine's) goes to a dedicated ledger, and only counts as "learned" when
Brian explicitly acknowledges it. Until then, do NOT treat it as his buy-in or decision.

## Tooling (hard-coded, in /home/successbrian/scripts/)
- `brian_share.py "<insight>" [--source agent] [--importance normal|high|critical]`
    → INSERT into `altair.brian_learnings` (status=unshared).
- `brian_ack.py list`   → print unshared + shared items still needing Brian's awareness.
- `brian_ack.py <id>`   → mark acknowledged (sets acknowledged_at, status=acknowledged).

## Table
`altair.brian_learnings`: id, content, source, importance, status
(`unshared` → `shared` → `acknowledged`), created_at, shared_at, acknowledged_at.
Indexed on status.

## Workflow
1. Background work produces an insight that matters to Brian → `brian_share.py` it.
2. Surface unshared items in the morning brief / 9pm window (see the `gemini-ecosystem`
   skill, "Brian Notification Preferences": one notification per item, 9pm, never during
   work hours).
3. When Brian confirms he learned it → `brian_ack.py <id>`.

## Pitfall
Do NOT write an insight ONLY to `second_brain` and assume Brian now knows it. `second_brain`
is machine knowledge; `brian_learnings` acknowledged is Brian knowledge — two different
tracks. Do NOT treat an unacknowledged insight as a decision Brian is on board with, and do
NOT let the ecosystem quietly accumulate "knowledge" the human never saw. Surfacing +
acknowledgment is a required step, not optional.
