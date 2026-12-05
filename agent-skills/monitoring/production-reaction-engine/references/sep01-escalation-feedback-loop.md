# Sep 01 2026 — Escalation Feedback Loop Bugs in production_reactions.py

## Symptoms
Running `production_reactions.py` processes 162 alerts in a single run, repeatedly
escalates the same metrics to Brian, and enters an infinite feedback loop where
new "ESCALATED" rows keep getting inserted.

## Bug 1: get_active_alerts() ignores acknowledged-but-unresolved alerts

**Location**: `~/.hermes/scripts/production_reactions.py`, line ~64

**Broken query**:
```sql
WHERE resolved = false AND acknowledged = false
```

**Fixed query**:
```sql
WHERE resolved = false
```

**Root cause**: The original query filtered out acknowledged alerts. When a fix
succeeds and marks an alert `acknowledged=true`, it disappears from the query.
But if the same metric fires again (a new alert row with a new ID), the engine
picks it up, "fixes" it, marks it acknowledged — and the cycle repeats every
few minutes. Acknowledged alerts that are still unresolved (fix worked but metric
is still below target) must be re-evaluated each cycle.

**Impact**: Engine never sees acknowledged alerts, so it cannot mark them
resolved. Every new firing gets the same treatment. No convergence.

## Bug 2: escalate_to_brian() inserts new unacknowledged rows

**Location**: `~/.hermes/scripts/production_reactions.py`, `escalate_to_brian()` function, ~line 457

**Broken behavior**:
```python
ch.execute("""
    INSERT INTO production_alerts
        (pipeline_name, metric_name, ...)
    VALUES (...)
    ON CONFLICT DO NOTHING
""")
```

The escalation path inserts a new row into `production_alerts` marked
`acknowledged=false`, `resolved=false`. This new row is immediately picked up
by `get_active_alerts()` on the next cycle, triggering the same escalation
logic again — creating an infinite escalation chain.

**Fix**: Do NOT insert into `production_alerts` from `escalate_to_brian()`.
The function should only write to `successbrian_outbox`. If tracking is needed,
use a separate audit table or a dedicated column, not a row that re-enters the
alert queue.

## Bug 3: Fix functions return True on systemd restart even when throughput stays low

**Location**: `restart_msv_lookup()` and other fix functions

When the systemd restart succeeds (`returncode == 0`), the function returns `True`.
The engine interprets this as "fix worked" and marks the alert acknowledged —
even though MSV throughput may still be 400/hr vs 2708/hr target. The metric
will fire again in the next cycle.

**Fix**: The restart fix functions should return `None` (not `True`) when the
fix is applied but the outcome is uncertain. Only return `True` when throughput
is actually confirmed recovered. Alternatively, return a tuple `(fixed: bool,
actual_value: float)` so the engine can decide whether to acknowledge.

**Workaround applied in session**: Restart was accepted but the alert was not
acknowledged — the engine continued to restart every few minutes because the
metric never recovered, eventually timing out the 300s cron run.

## Verified working: Fixed query

Tested via execute_code against live DB:
- Fixed query returns 10 rows (acknowledged + unresolved old alerts)
- Old query returned 0 rows (all were acknowledged)
- Resolved rows correctly excluded from both

## ⚠️ IMPORTANT (Sep 5 2026): Fix NOT Applied to Script

Despite this reference documenting the fix, `production_reactions.py` line 66 still
uses the ORIGINAL filter `WHERE resolved = false AND acknowledged = false`. The SKILL.md's
claim "Status: fixed in script" is INCORRECT. Confirmed Sep 5 2026 by reading the actual
script source. The `get_active_alerts()` function in the live script has NOT been updated.
All verification of "No active alerts" must account for this — use the two-layer pattern:
dry-run returns "No active alerts" when all alerts are acknowledged, but
`SELECT COUNT(*) FROM production_alerts WHERE resolved = false` shows acknowledged-but-unresolved
alerts still exist. See `production-reaction-runbook` skill's references.

## Related bugs (pre-existing, already documented in SKILL.md)

- Deferred escalation timing bug (fixed Sep 1 2026)
- Exact-match outbox dedup bypass when message text varies
- Stale PID cache in restart functions
- MSV worker grep pattern wrong (`msv_lookup` vs actual `msv_scraper`)
