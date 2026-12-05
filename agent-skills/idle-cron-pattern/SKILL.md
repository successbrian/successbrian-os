---
name: idle-cron-pattern
description: Detect and handle IDLE cron cycles with no new fine-detail.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Idle Cron Pattern

Use when cron-triggered gap detection finds second_brain populated only with automated heartbeat noise and user_daily_log empty.

## Detection Rules
- If `user_daily_log` has 0 rows in the last 14 days AND second_brain has 50%+ identical heartbeat entries → NO new fine-detail exists
- If question_engine has 50+ unanswered items AND all new questions fall on topics with 3+ variants already → DO NOT INSERT
- IDLE is the correct response in these cases

## Decision Flow
1. Query user_daily_log (last 14 days)
2. Query second_brain (expiring > now) — count unique vs duplicate entries
3. Query question_engine unanswered count
4. Check dedup: are ALL potential questions on topics with 3+ variants?
5. If yes → respond IDLE
6. If no → insert single highest-value question