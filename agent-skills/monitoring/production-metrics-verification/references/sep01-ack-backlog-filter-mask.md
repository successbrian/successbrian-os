# Sep 1 2026 — Reaction Engine `--alerts` Filter Hides Acknowledged Backlog (Pattern 11)

## Session context

Cron run: `production_reactions.py` at 00:04 CT (Sep 1).
Pre-run script: `No active alerts to react to.`
Engine result: `No active alerts to react to.` (exit 0)
Direct DB query result: 86 acknowledged-unresolved alerts, 63 resolved, 0 unack-unresolved.

## What happened

1. Pre-run script's "no active alerts" message comes from `production_reactions.py --alerts`, which queries `production_alerts WHERE resolved = false AND acknowledged = false`.
2. That filter is correct for "things I haven't seen yet" but WRONG for "things that need attention right now." Acknowledged alerts can stay open for hours because the engine acknowledges but never auto-resolves.
3. A 5-min cycle in `production_tracker.py` re-inserts the same root cause as a new alert id instead of upserting, so the backlog of "stacked" `ESCALATED: ESCALATED:...` rows keeps growing even though the underlying condition is the same.
4. The engine IS escalating correctly — verified `successbrian_outbox` priority-1 messages at 23:11-23:12 CT on Aug 31. The 30-min ecosystem check at 23:33 confirmed "all systems green."
5. So the engine is working; the report message is misleading.

## Numbers from this session

- `production_alerts` total: 149
- `resolved=false, acknowledged=true`: 86 (the hidden backlog)
- `resolved=true`: 63
- `resolved=false, acknowledged=false`: 0 ← what the engine sees
- Most recent outbox priority-1 from altair: 23:12 Aug 31 (escalation), 23:33 Aug 31 (30-min check)
- Most recent run: 00:04 Sep 1 (this cron)

## What the engine ACTUALLY escalated recently

From `successbrian_outbox WHERE agent='altair'` at 23:11-23:12:
- `revenue.revenue_hour = 0.0 (target 6.85, critical)` — priority 1
- `oliabo_signups.personal_signups_hourly = 0.0 (target 0.04, critical)` — priority 1
- A test/verify ESCALATION message (from earlier test cycle) — also priority 1

Both real conditions. Both already in Brian's hands via the outbox. Nothing more to do this cycle.

## Why "silence" was the right answer

The engine is functioning: it escalated the critical revenue + Oliabo alerts at 23:11-23:12, the 30-min check at 23:33 confirmed green state, and this 00:04 run found no new un-ack alerts to act on. Re-escalating the same already-escalated conditions would spam Brian. The backlog accumulation is a structural issue (Patterns 8/9 root causes + no auto-resolve), not a "reaction engine broken" issue.

## When to NOT be silent

If the cron runs and BOTH `--alerts` returns 0 AND `successbrian_outbox` priority-1 traffic has been silent for >2 hours during a known-bad period (e.g., Oliabo campaigns stalled, MSV throughput zero for 4+ hours), then:
- Check `ack_open` count — if > 50 and growing, the engine has lost its way.
- Manually call `production_reactions.py --fix-revenue` / `--fix-oliabo` / `--fix-msv` to force reactions.
- File an `escalate_to_brian()` for the root cause, not for individual alerts.

## Reference for filter fix (Pattern 11 main skill)

```python
# production_reactions.py — get_active_alerts()
WHERE resolved = false
  AND (
    (acknowledged = false)
    OR (acknowledged = true AND triggered_at < NOW() - INTERVAL '90 minutes')
  )
```

## Why this matters

A future agent running this cron and getting "no active alerts" could wrongly assume everything is fine. The right diagnostic move is ALWAYS:
1. Run the engine (or read the pre-run output).
2. If silent, query `successbrian_outbox WHERE agent='altair' AND priority=1 AND created_at > NOW() - INTERVAL '2 hours'`.
3. If outbox shows recent priority-1 messages, engine is fine — silence is correct.
4. If outbox is silent during a known-bad period, the filter is hiding real problems.
