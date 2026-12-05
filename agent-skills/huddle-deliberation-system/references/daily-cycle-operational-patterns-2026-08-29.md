# Daily Cycle Operational Patterns — Verified Aug 29, 2026

## Normal Success Path

When `daily_cycle.py` reports **"No huddles needed today - all minimums met, no pending requests"**,
this is the EXPECTED healthy state, **not** a bug or a no-op. It means:

1. **Phase 1 scan** ran and completed (may find 0-N upgrade potentials; creates/dedups requests).
2. **Phase 2 agenda** called `determine_todays_huddle_targets()` which returned an empty list.
3. The script exited cleanly — Phase 3 (huddles), Phase 4 (post-huddle learning), and
   Phase 5 (ecosystem services) were correctly skipped.

The script exits in seconds (no `hermes chat` subprocess spawns) because **no huddles were triggered**.
Background execution is still recommended (pitfall #11) in case a huddle *is* triggered, but a
fast foreground exit confirms the healthy path.

## Decision Tree: When Does a Huddle Get Triggered?

`determine_todays_huddle_targets()` evaluates THREE conditions. Any one adds a VP to targets:

| Condition | Rule | Trigger threshold |
|-----------|------|-------------------|
| Minimum cadence | VP completed-huddle count this week < min_huddles_per_week | Below minimum |
| Pending requests | 2+ pending huddle_requests target the same VP | >=2 requests per VP |
| CEO decision | Any pending request with request_type='ceo_decision_needed' | 1 (targets meghan-alpha) |

**Key insight**: A single pending request targeting a VP (e.g., the "Unmanaged gateway
processes" request targeting lyra) does NOT trigger a huddle. The threshold is 2+ requests
for the same VP. This prevents huddles from firing on routine single-item alerts.

## Cadence Counting: UNION ALL Fix (pitfall #13 of huddle-management-system)

`get_huddle_counts_this_week()` counts huddles where the VP appears as EITHER left_agent OR
right_agent, via a UNION ALL subquery. Before the fix, only right_agent matches were counted,
making left-initiated huddles (e.g. meghan-alpha as CEO) invisible and causing false
minimum_cadence flags every day.

**Verified Aug 29**: meghan-alpha showed 10/2 completed huddles (passed minimum).

### Canonical cadence query

```sql
-- Run in ecosystem_central
SELECT agent, COUNT(*)
FROM (
    SELECT left_agent AS agent
    FROM public.huddle_sessions
    WHERE status = 'completed'
    AND started_at >= DATE_TRUNC('week', NOW())
    UNION ALL
    SELECT right_agent AS agent
    FROM public.huddle_sessions
    WHERE status = 'completed'
    AND started_at >= DATE_TRUNC('week', NOW())
) AS huddles
GROUP BY agent
ORDER BY agent;
```

## Scan to Dedup to Agenda Flow

1. `scan_for_upgrade_potentials()` runs in Phase 1 and returns a list of dicts.
2. For each finding, `create_request()` is called -- it dedups on
   (source_agent, request_type, title) within a 48-hour window.
3. If the same finding was already scanned earlier today, `create_request` returns the
   EXISTING request UUID -- no duplicate row is inserted.
4. In Phase 2, `get_pending_requests(since_hours=48)` retrieves all pending requests
   within the same 48h window. The dedup key matches the agenda window exactly.

**Verified**: On Aug 29, the daily cycle scan at 04:15 found "Unmanaged gateway processes"
and `create_request` returned the existing UUID (created at 04:12 by the scan cron).
No duplicate was created.

## Profile Directory Check (Gamma-node skip)

`daily_cycle.py` checks `os.path.isdir(PROFILES_DIR/vp)` before attempting a huddle.
VPs with no local profile (Gamma-node agents like meghan-alpha's other instances) are
skipped with a log message.

**Verified Aug 29**: All 7 VPs in VP_AGENTS have local profiles:
- meghan-alpha, dealsdesk, oliabo-lead, trafficstreemz, vera, real-estate-lead, lyra

## Naming Caveat: real-estate-lead vs real-estate-intel

The A2A hub registers this agent as `real-estate-intel`, but the Hermes profile directory
is `real-estate-lead`. The VP_AGENTS list and run_huddle.py's cross_vp_keywords correctly
use `real-estate-lead` (the profile name). The A2A registration name is stale -- do NOT
change VP_AGENTS to match.

## Orphaned Session Check

Before running the daily cycle, check for orphaned active sessions:

```sql
SELECT id, left_agent, right_agent, started_at
FROM public.huddle_sessions
WHERE status = 'active'
ORDER BY started_at DESC;
```

If any exist with no corresponding daily_cycle.py process running, clean up in FK order:
huddle_followups -> huddle_agreements -> huddle_tasks -> huddle_messages -> huddle_sessions.
