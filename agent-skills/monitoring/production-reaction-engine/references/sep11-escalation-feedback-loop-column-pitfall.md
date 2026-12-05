# Sep 11 2026 — Escalation Feedback Loop & Column Index Pitfall in production_reactions.py

## Confirmed Escalation Feedback Loop (Sep 11 2026)

### Symptoms
- Dry-run shows "No active alerts to react to" (all alerts acknowledged)
- DB shows 5 acknowledged-but-unresolved alerts (all below target thresholds)
- Root cause: `escalate_to_brian()` inserts new unacknowledged rows into `production_alerts` table

### How the Feedback Loop Works
1. `react_to_alert()` calls `escalate_to_brian()` for an alert
2. `escalate_to_brian()` inserts a new row into `production_alerts` with:
   - `acknowledged = false`
   - `resolved = false`
   - Same pipeline/metric as the original alert
3. Next cron cycle runs `get_active_alerts()` which selects `WHERE resolved = false AND acknowledged = false`
4. The newly inserted row matches this criteria → triggers another escalation
5. Cycle repeats indefinitely

### Root Cause Analysis
- **Bug 1 (confirmed)**: `get_active_alerts()` still uses `WHERE resolved = false AND acknowledged = false` (line ~64 in production_reactions.py)
  - Should be `WHERE resolved = false` (acknowledged alerts should still be processed)
  - Confirmed: Old query returns 0 rows, fixed query returns 10 rows (all acknowledged-but-unresolved)

- **Bug 2 (confirmed)**: `escalate_to_brian()` inserts new rows into `production_alerts` with:
  ```python
  ch.execute("""
      INSERT INTO production_alerts
          (pipeline_name, metric_name, ...)
      VALUES (...)
      ON CONFLICT DO NOTHING
  """)
  ```
  - Inserts new rows with `acknowledged=false`, `resolved=false`
  - These rows are immediately picked up by `get_active_alerts()` → infinite escalation loop

- **DeepSeek hard-stop mismatch**: `check-deepseek-balance.sh` reads from `real-estate-lead/.env` but active profile is `altair`
  - Returns `KEY_NOT_FOUND` even if altair profile has valid key
  - Confirmed: `grep -c 'DEEPSEEK_API_KEY' /home/successbrian/.hermes/profiles/altair/.env` = 0
  - This creates false hard-stop state for vera_enricher.vera_throughput

## Column Index Pitfall (Critical)

**Problem**: The `get_active_alerts()` function returns a 10-tuple:
```python
(id, pipeline_name, metric_name, current_value, threshold_value, severity, message, suggested_action, triggered_at, goal_id)
```

But my custom queries were returning 11 columns (adding `direction`):
```python
SELECT id, pipeline_name, metric_name, current_value, threshold_value, direction, severity, message, suggested_action, triggered_at, goal_id
```

This caused:
- `alert[8]` to be `triggered_at` instead of `suggested_action`
- `alert[9]` to be `goal_id` instead of `triggered_at` (wait, no - actually the tuple shifted)
- When I used `alert[8]` thinking it was `suggested_action`, it was actually `triggered_at`
- This caused IndexError when accessing `alert[8]` in `react_to_alert()`

**Correct approach**: Use the exact column structure from `get_active_alerts()`:
```python
# Correct indexing (10 columns total):
pipeline_name = alert[1]
metric_name = alert[2]
current_value = float(alert[3])
threshold_value = float(alert[4])
severity = alert[5]
message = alert[6]
suggested_action = alert[7]  # 8th column (0-indexed)
triggered_at = alert[8]
goal_id = alert[9]  # 10th column (0-indexed)
```

## DeepSeek Hard-Stop Verification (Confirmed Sep 11 2026)

- `check-deepseek-balance.sh` returns `{"error":"KEY_NOT_FOUND"}` 
- This happens because it reads from `/home/successbrian/.hermes/profiles/real-estate-lead/.env`
- Active profile is `/home/successbrian/.hermes/profiles/altair/.env`
- `grep -c 'DEEPSEEK_API_KEY' /home/successbrian/.hermes/profiles/altair/.env` = 0
- **This means DeepSeek is effectively DEPROVISIONED** (no account configured) despite potential account existing elsewhere
- **Hard stop applies**: All DeepSeek-dependent fixes (restart_vera_worker, email pipeline, Oliabo email enrichment) must be SKIPPED

## Root-Cause Dedup Validation (Confirmed)

- `vera_enricher.vera_throughput` and `email_engagement.emails_sent_hour` share the same DeepSeek hard-stop root cause
- Only one escalation needed - the other metrics are correctly suppressed by cooldown/dedup
- `should_escalate_to_brian()` pattern (`f"%{pipeline}%{metric}%\" AND f"%PRODUCTION ALERT%{pipeline}.{metric}%\"`) correctly checks 6h cooldown in outbox

## Critical Takeaway
When running the production reaction gate manually:
1. Always verify DB state first (acknowledged=true AND resolved=false)
2. Always check cooldown via `should_escalate_to_brian()` pattern
3. NEVER assume dry-run is accurate - verify live DB state
4. DeepSeek DEPROVISIONED = hard stop, no account exists, manual provisioning required at platform.deepseek.com/account