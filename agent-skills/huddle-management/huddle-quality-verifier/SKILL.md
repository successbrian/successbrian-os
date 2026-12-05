---
name: huddle-quality-verifier
description: Verify huddle results are substantive after cycles.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Quality Verifier

Run after any huddle cycle to catch empty no-op results, orphaned sessions, and duplicate agreements (pitfalls #9, #11, #15 from huddle-management-system). Automated script: `scripts/verify_huddle_quality.py` (included).

## Quick Checks

```bash
# 1. Orphaned active sessions
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT id, left_agent, right_agent FROM public.huddle_sessions WHERE status='active' AND started_at < NOW() - INTERVAL '5 minutes';"

# 2. Empty huddles (noop markers in messages)
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT s.id FROM public.huddle_sessions s JOIN public.huddle_messages m ON s.id=m.session_id WHERE s.status='completed' AND (m.content LIKE '%Initializing agent%' OR m.content LIKE '%timeout%' OR m.content LIKE '%Goodbye%') GROUP BY s.id;"

# 3. Duplicate agreements
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT session_id, COUNT(*) cnt FROM public.huddle_agreements GROUP BY session_id HAVING COUNT(*) > 3 LIMIT 10;"
```

## Automated Script

`scripts/verify_huddle_quality.py` — run `python3 verify_huddle_quality.py [--hours N]`.

## Decision Rule

If any check fires: flag in report, don't count huddle as substantive. Orphaned sessions delete in FK order: huddle_followups → huddle_agreements → huddle_tasks → huddle_messages → huddle_sessions. Empty huddles: verify provider with `hermes chat -q "OK" --provider kilocode -m stepfun/step-3.7-flash:free`.
