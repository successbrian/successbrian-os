# Manual Escalation via escalate_to_brian() — Tuple Format

When running escalation outside the normal `react_to_alert()` flow (e.g., manual escalation after a fix fails), `escalate_to_brian()` requires a **tuple**, not a dict. Passing a dict causes `KeyError: 1`.

## Tuple format (indices)

| Index | Field | Example |
|-------|-------|---------|
| 0 | id (placeholder) | `None` |
| 1 | pipeline_name | `'oliabo_leads'` |
| 2 | metric_name | `'leads_produced_hour'` |
| 3 | current_value | `0.0` |
| 4 | threshold_value | `45.0` |
| 5 | severity | `'critical'` |
| 6 | message | `'Oliabo leads not being produced'` |
| 7 | (unused by escalate_to_brian) | — |
| 8 | suggested_action | `None` |
| 9 | goal_id | `None` |

## Example

```python
from production_reactions import escalate_to_brian

alert = (None, 'oliabo_leads', 'leads_produced_hour', 0.0, 45.0, 'critical',
         'Oliabo leads not being produced', None, None)
escalate_to_brian(conn, alert, force=False)
```

`force=True` bypasses the 6h cooldown check. Use `force=False` (default) and check `should_escalate_to_brian()` first.

## What it writes to

1. `production_alerts` — new row with `message = "ESCALATED: {severity}"` (acknowledged=false, resolved=false)
2. `successbrian_outbox` — `PRODUCTION ALERT: {pipeline}.{metric} = {current} (target {threshold})\n{message}`

## Pitfall

`escalate_to_brian()` inserts into `production_alerts` with `acknowledged=false`. This new row is picked up by `get_active_alerts()` (which filters `resolved=false AND acknowledged=false`), potentially re-triggering the cycle. See `references/sep01-escalation-feedback-loop.md`. Use `force=False` and verify cooldown state before manual escalation.