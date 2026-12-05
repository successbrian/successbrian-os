---
name: auto_huddle-execution-patterns
description: Run and troubleshoot auto_huddle.py cron huddles
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# auto_huddle-execution-patterns

## DB Path & Script
- **DB path**: `/home/successbrian/ecosystem_central.db` (NOT huddle_system.db)
- **Script**: `/home/successbrian/scripts/auto_huddle.py`
- **Database**: ecosystem_central.db contains huddle_sessions, huddle_messages, and other huddle-related tables

## Mode Detection
- **morning-briefing**: Mon/Tue/Thu/Fri 8:25-35 AM (default run time)
- **night-strategic**: Mon/Tue 11:30 PM - 12:35 AM
- **post-shift-exec**: Thu/Fri 2:10-20 AM
- **weekly-council**: Sat 7:25-8:35 AM

## VPs Involved (9 total)
- dealsdesk, enrichment-specialist, gotbackup, lyra, mavity, monetization-specialist, onetrade, real-estate-lead, vera

## LLM Chain
- **Primary**: Gemini API (DeepSeek balance negative as of Sep 4 2026)
- **Fallback**: Ollama (qwen2.5:1.5b model) when Gemini returns HTTP 400/401/403
- **Fast fail**: 5s probe checks API key validity before expensive retries
- Temperature 0.7, max_tokens 800 per VP call

## Runtime Characteristics
- **9 VPs × 2 rounds**: ~17 minutes total runtime (morning-briefing mode)
- **Per VP response**: ~40-50 seconds via Ollama fallback (qwen2.5:1.5b)
- **Total messages**: 21 (9 VP responses + Altair synthesis + topic markers)
- Each round = 9 VP responses + 1 Altair synthesis = 10 LLM calls

### Orphaned Session Hazard (critical)
The script INSERTs a `status='active'` session record BEFORE executing rounds (see create_session at line 421). If the process is killed/times out mid-run, the session stays `active` forever with `rounds_total=0` and partial messages.

**Observed**: Session 75 created at 08:02 on Sep 17 2026, status=active, rounds_total=0, topics_count=0 — never completed because the first foreground run hit the 300s terminal timeout. Session 76 (second run at 08:08) completed cleanly.

**Prevention**: Run in background mode (`terminal(background=true)` + `notify_on_complete=true` if available, else poll manually). The terminal cap is 600s max foreground; a 9-VP × 2-round huddle needs ~1020s.

**Post-crash cleanup**: If a session is stuck `active` with `rounds_total=0`:
1. Verify no live process is writing to it: `ps aux | grep auto_huddle`
2. Delete orphaned rows in FK order: huddle_messages → huddle_agreements → huddle_sessions
3. SQL: `DELETE FROM huddle_messages WHERE session_id IN (SELECT id FROM huddle_sessions WHERE status='active' AND rounds_total=0 AND created_at < NOW() - INTERVAL '30 minutes')`

### Related Pitfalls (huddle-management-system skill #11, #15, #16, #17)
These govern daily_cycle.py / huddle_management.py but share the same DB schema and orphan risk:
- #11: Stuck `active` sessions from mid-run crashes/timeouts
- #15: kilocode/free timeout → empty completed sessions (check huddle_messages for `[timeout]`)
- #16: kilo-auto/free hangs on large prompts (~8KB) — use stepfun/step-3.7-flash:free instead
- #17: Parser drops content when agents use variant action keywords

## Verification
After any huddle run, confirm:
1. `SELECT * FROM huddle_sessions ORDER BY id DESC LIMIT 3;` in ecosystem_central.db
2. Latest session has `status='completed'` and `rounds_total > 0`
3. No `status='active'` sessions older than 30 min with `rounds_total=0` — clean them up
4. `SELECT COUNT(*) FROM huddle_messages WHERE session_id = <latest>` matches expected VP count × rounds + Altair syntheses + topic markers
