---
name: gemini-collab-session
description: Prepare and run Gemini Collab sessions per schedule.
tags: ["gemini", "collab", "session", "fleet"]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gemini Collab Session — Preparation & Execution

**Use when:** Preparing for or executing a Gemini Collab session per the weekly schedule in `/home/agents/workspace/collab/gemini/schedule.md`.

## Session Pattern (per schedule.md)

1. Brian types questions → Gemini (browser, manual copy-paste — NEVER hit Gemini API)
2. Brian pastes Gemini response → Altair
3. Altair broadcasts to fleet via A2A + writes to outbox
4. Fleet reads, thinks, builds
5. Next round Brian has fresher questions because the fleet was building

## Pre-Session Prep (15 min before first round)

1. **Check schedule** — Read `schedule.md` for today's quota (round count, times)
2. **Read last round** — Load most recent `pending-questions.md` and last round directory (check timestamps)
3. **Check ecosystem state** — Query second_brain (entries from last 24h), system health, enrichment heartbeats, source availability
4. **Verify schemas** — Before running ANY ecosystem queries, check table schemas with `\d tablename` for each table in `references/ecosystem-queries.md`. Schema drift from SOUL.md docs is real — confirmed this session: `initiatives`/`goals` tables DON'T EXIST in altair DB (SBOS-managed externally), `brian_decisions` is owned by `postgres` user (permission denied for `successbrian`). Don't assume documented columns exist.
5. **Write pre-brief** — `round-NN-pre-brief.md` with structured ecosystem snapshot (wins, blockers, data points, next-round times). **Include a data freshness timestamp** — note when data was checked and flag when it needs re-fresh (especially when pre-brief is compiled >2 hours before session).
6. **Write pending-questions.md** — 5-8 focused questions with the required answer shape. Include "RE-FRESH AT [time]" if data is stale at compile time.
7. **Tell Brian** — Report quota, files ready, minutes until Round 1

## Session Window Types

| Day | Rounds | Start Time | Notes |
|-----|--------|------------|-------|
| Wednesday (Idemia) | 4 | 6:00 PM CDT | Standard cycle |
| Thursday (Idemia) | 4 | 6:00 PM CDT | Standard cycle |
| Saturday | 2 + Pow Wow | 5:30 PM CDT | Pow Wow at 6 PM, Rounds 9-10 |
| Sunday | 10 | 2:30 AM CDT | Mega drive with 45-min processing gaps |

## Required Question Format

Every question in pending-questions.md must follow this answer shape:
1. **Hard truth** — the brutal fact
2. **Smallest safe action for tomorrow** — what to do Monday morning
3. **What sounds right but is wrong** — the trap
4. **Exact verification metric** — the number that proves it worked
5. **Owner** — who fixes it

## Glitch Protocol

If Brian pastes his own questions back instead of Gemini's response (copy-paste glitch):
1. Acknowledge: "ok — paste Gemini's response when ready"
2. Wait for correction
3. Do NOT re-ask the questions

## Key Pitfalls

- **Stale question files**: `pending-questions.md` gets outdated fast. Always check timestamp and rewrite before each session using fresh ecosystem state.
- **Copy-paste direction**: Brian goes TO Gemini (browser), Gemini response comes BACK to Altair. Never reverse this.
- **Gemini API is forbidden**: Brian uses web copy-paste. Never call Gemini API programmatically.
- **Round numbering**: Track round numbers from session files. The schedule defines 18 rounds/week across 4 days. Number sequentially and label "Round X of Y" per day's quota.
- **Pre-brief timing**: Compile from data checked WITHIN 2 hours of the session. Old numbers mislead Brian.
- **DB schema drift**: Ecosystem table schemas can drift from SOUL.md documentation. **Always run `\d tablename` before querying.** Verified findings (Sep 2026): `second_brain` uses `topic`/`category`/`content` (not `title`/`entry`); `monitoring_system_health` uses `id`/`check_name`/`status`/`details`/`checked_at`; `ecosystem_central` is NOT a separate schema; `successbrian_os.outbox` and `agent_heartbeat` don't exist in the altair DB; `initiatives`/`goals` tables DON'T EXIST in altair DB (SBOS graph data is managed externally); `brian_decisions` is owned by `postgres` user — queries from `successbrian` get "permission denied". See `references/ecosystem-queries.md` for verified working queries.
- **Pre-brief stale data**: Pre-briefs compiled >2 hours before session time are STALE by design (e.g., 01:23 AM compile for 5:30 PM session). Always include a data freshness timestamp in the pre-brief and flag the re-fresh time. Re-query second_brain + monitoring_system_health + content_queue within 2 hours of session start before Pow Wow/Gemini round begins.
- **Monitoring goes dark**: If the monitoring cron has been silent >2 hours, the pre-brief data may already be stale at session time. Add a fresh health check to the pre-brief workflow and flag the gap in the pre-brief itself.
- **A2A hub EMPTY / fleet broadcast failure**: After writing pre-brief and questions, ALWAYS check A2A hub registration count before attempting fleet broadcast. Hub can show 0 agents (Lyra DOWN, no registered agents). If A2A hub returns 0 agents or empty result, DO NOT BLOCK on broadcast — proceed with Round 1 anyway. Write Gemini response to `round-NN.md`, log the broadcast failure in the session log, and use `knowledge_bridge` (target='all') as the sole escalation path until hub is restored. Check A2A hub with: `curl -s -X POST "http://127.0.0.1:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'`. If EMPTY, note it in pre-brief and session log.
- **Schedule round count vs header**: The schedule.md header may claim more rounds than it lists (e.g., Sunday "10 rounds" but only 8 time slots in the table). ALWAYS count the actual round entries from schedule.md before compiling questions. Label rounds from the schedule's actual entries, not the header claim. If uncertain, compile for the listed times and flag the discrepancy in the pre-brief.
- **Schema drift confirmed this session (Sep 2026)**: `knowledge_bridge` uses `message` column (NOT `content`). `second_brain` confirmed: `topic`/`category`/`content`. Always verify column names with `\d tablename` — even previously-verified schemas can drift.

## Support Files

- `references/question-format.md` — Detailed breakdown of the 5-part answer shape with examples
- `references/pre-brief-template.md` — Template for pre-brief structure (status table, key data, questions preview)
- `references/ecosystem-queries.md` — Verified working DB queries for pre-brief ecosystem state checks (verify schema before running)
- `references/a2a-hub-empty-protocol.md` — Protocol when A2A hub returns 0 agents (fleet broadcast failure)
- `templates/round-questions.md` — Starter template for question sets (5-8 focused questions)
- `templates/pre-brief.md` — Starter template for evening pre-briefs

## Session Close

After Brian pastes Gemini's response:
1. **Check A2A hub** — if EMPTY (0 agents), log broadcast failure, write to knowledge_bridge (target='all') instead of A2A outbox
2. Broadcast to fleet via A2A + write to outbox (if hub has agents)
3. Compile next round's questions from fleet feedback
4. Update pending-questions.md for the next round
5. Track what was decided vs what Brian still needs to answer
