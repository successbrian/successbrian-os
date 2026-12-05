# Sep 4 2026 — Reaction Engine Idle-Run Verification

## Context
Production reaction engine cron run. Pre-run collection script reported
"No active alerts to react to." End-of-cycle task: run the engine, cross-check
against live DB, and report deltas only (or `[SILENT]`).

## Verification recipe (cross-check script vs live DB)
1. `python3 production_reactions.py --dry-run` → printed `No active alerts to react to.` (exit 0).
2. Independent psql against `ecosystem_central.public.production_alerts`:
   ```sql
   SELECT id, pipeline_name, metric_name, current_value, threshold_value,
          severity, resolved, acknowledged, triggered_at
   FROM production_alerts
   WHERE resolved = false AND acknowledged = false
   ORDER BY severity DESC, triggered_at ASC;
   ```
   Result: `(0 rows)`.
3. Both agree → no fixable problem, nothing changed since last run → respond `[SILENT]`.

DB connection (from `production_reactions.py` defaults): host `127.0.0.1`, port `5432`,
dbname `ecosystem_central`, user `postgres`, password `sombalance`.

## Corrected state: `get_active_alerts()` filter
`production_reactions.py` line 66 still reads:
```sql
WHERE resolved = false AND acknowledged = false
```
The `acknowledged = false` clause is present and intentional: it keeps
in-progress (already-acknowledged) alerts out of the reaction set so fix
functions do not re-run each cycle. This session's `--dry-run` executed
against this exact filter and returned 0 rows, confirming it is the live
filter.

The umbrella SKILL.md claims `get_active_alerts()` was "fixed in script" to
`WHERE resolved = false` only — **that claim is inaccurate** for the current
file. The script was not altered; the `acknowledged = false` clause remains.

## Decision rule (idle cron / silent path)
When dry-run AND a direct
`SELECT ... FROM production_alerts WHERE resolved = false AND acknowledged = false`
both return 0 rows, AND nothing changed since the last run, respond with
exactly `[SILENT]` — no fix, no escalation, no report.

See also: `production-metrics-verification` Pattern 11 ("Ack-Then-Recur") for the
broader `acknowledged = false` lifecycle, and the dedup code excerpt at
`production_tracker.py` lines 654-658.
