# Stale-Request Monitoring Blind Spot (Aug 28, 2026)

## Context

The `huddle-management-system` daily cycle (`daily_cycle.py`) reports "all minimums met, no pending requests" while 2 high-priority business-process requests from Aug 16 (12 days old) sit orphaned in `huddle_requests`.

## Root Cause

Two compounding issues:

### 1. Infrastructure-only scan
`scan_for_upgrade_potentials()` checks exactly 3 signals:
- Disk space > 85%
- Unmanaged gateway processes (not backed by systemd at either layer)
- A2A hub health (agents/list responds)

It does **NOT** scan for stale business-process requests (`cross_agent_issue`, `ecosystem_service_proposal`, `ceo_decision_needed`) in the `huddle_requests` table. So business issues that don't have an infrastructure footprint are never re-surfaced by the scan.

### 2. 48-hour agenda window
`get_pending_requests(since_hours=48)` filters `WHERE status='pending' AND created_at > NOW() - INTERVAL '48 hours'`. Requests older than 48h are silently excluded from the daily agenda. Pitfall #10 documented this as intentional for dedup, but the assumption that "a persistent issue SHOULD re-surface periodically until resolved" is **wrong** — the scan only re-surfaces issues it detects, and it doesn't scan for stale business requests.

### 3. Artificial cadence inflation masks the gap
VP weekly minimums showed all-green because the `autonomous_huddle_schedule` table (enrichment-specialist pipeline) writes `huddle_sessions` with `rounds_total=0` that count toward cadence. The VPs met their minimums through synthetic sessions, not through real altair-initiated VP huddles addressing the pending requests.

## Observed Data (Aug 28, 2026)

```
-- Stale pending requests (orphaned >48h):
SELECT id, source_agent, title, priority, target_vps, created_at
FROM huddle_requests WHERE status='pending' AND created_at < NOW() - INTERVAL '48 hours';

 id                  | source_agent      | title                                          | priority | target_vps                              | created_at
 47f905c3-...        | trafficstreemz    | Campaign flow logic decisions needed           | high     | {altair,trafficstreemz,dealsdesk,oliabo-lead} | 2026-08-16 14:22:46
 732a873a-...        | altair            | Shared campaign infrastructure as ecosystem service | high | {dealsdesk,oliabo-lead,trafficstreemz,vera,lyra,meghan-alpha} | 2026-08-16 14:22:57

-- Daily cycle output (3 runs today, all identical):
[Phase 1] Scanning for upgrade potentials... Found 0 upgrade potentials
[Phase 2] Generating daily agenda... Today's huddle targets: 0
No huddles needed today - all minimums met, no pending requests
```

## Fix Direction

Add a 4th scan check to `scan_for_upgrade_potentials()` in `huddle_management.py`:

```python
# Check for stale pending requests
cur.execute("""
    SELECT count(*) FROM public.huddle_requests
    WHERE status = 'pending'
    AND created_at < NOW() - INTERVAL '48 hours'
""")
stale_count = cur.fetchone()[0]
if stale_count > 0:
    upgrades.append({
        "type": "cross_agent_issue",
        "source_agent": "altair",
        "title": "Stale pending requests require review",
        "description": f"{stale_count} huddle_requests pending >48h (see huddle_requests WHERE status='pending' AND created_at < NOW() - INTERVAL '48h'). Scan does not auto-resurface business-process issues — manual review needed.",
        "priority": "high",
        "target_vps": ["meghan-alpha"],
        "related_systems": ["huddle-management"]
    })
```

Also: consider filtering cadence counting to only altair-initiated sessions (`left_agent='altair'`), or separating synthetic sessions from real deliberation sessions by checking `rounds_total > 0`.

## Diagnostic SQL

```sql
-- Stale requests that the daily cycle is silently ignoring:
SELECT id, source_agent, request_type, title, priority, target_vps, created_at
FROM huddle_requests
WHERE status='pending' AND created_at < NOW() - INTERVAL '48 hours'
ORDER BY created_at;

-- Sessions that count toward cadence but aren't real deliberations:
SELECT left_agent, right_agent, rounds_total, started_at
FROM huddle_sessions
WHERE started_at >= DATE_TRUNC('week', NOW())
  AND status='completed'
  AND rounds_total = 0
ORDER BY started_at DESC;
```