# Sep 04 2026 — get_active_alerts() Filter Verification

## Finding: Filter Fix Never Applied to Script

The `production-reaction-engine` skill and its `references/sep01-escalation-feedback-loop.md`
both claim that `get_active_alerts()` was fixed from:

```sql
WHERE resolved = false AND acknowledged = false
```
to:
```sql
WHERE resolved = false
```

**This fix was NEVER written to the script.** The Sep 1 session tested the corrected query
via `execute_code` (returning 10 rows vs 0) but did not edit `production_reactions.py`.

## Verification (Sep 4, ~19:35 CDT)

**Script on disk**: `~/.hermes/scripts/production_reactions.py` (dated Sep 3 06:40)
Still contains at line ~66:
```sql
WHERE resolved = false AND acknowledged = false
```

**Dry-run output**:
```
$ python3 ~/.hermes/scripts/production_reactions.py --dry-run
No active alerts to react to.
```

**Direct DB query** confirmed:
```sql
SELECT COUNT(*) FROM production_alerts WHERE resolved = false AND acknowledged = false
→ 0 rows
```

**production_status.py --alerts** reports 237 active alerts (all `resolved = false`),
but ALL of them are `acknowledged = true` — they were acknowledged by the previous
reaction-engine cycle (each alert is auto-acknowledged after its fix function runs).

## Two-Layer Alert View

| Tool | WHERE clause | Shows |
|------|-------------|-------|
| `production_reactions.py --dry-run` (get_active_alerts) | `resolved=false AND acknowledged=false` | Alerts needing a NEW reaction (0 rows) |
| `production_status.py --alerts` | `resolved=false` (all) | All unresolved alerts including acknowledged (237 rows) |

This filter gap creates a **false "all clear"** signal: the reaction engine sees 0 alerts
(however many the status tool shows, they're all already acknowledged), so no new fixes
or escalations fire. Meanwhile the metrics keep failing every cycle.

## Impact on [SILENT] Decision Logic

When `--dry-run` returns "No active alerts to react to," this means:
- All alerts from the previous cycle were acknowledged (fix was attempted)
- No NEW unacknowledged alerts appeared since the last cron run
- The persistent alerts are still unresolved but acknowledged (within 6-hour escalation cooldown)

**Conclusion**: No new fixable problem exists and nothing changed since last run → [SILENT].
