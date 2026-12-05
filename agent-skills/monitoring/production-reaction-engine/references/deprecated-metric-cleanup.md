# Deprecated Metric Cleanup — Sep 5 2026

## Trigger

`personal_signups_hourly` monitoring was removed from the alerting system.
This session discovered lingering stale state in two places that needed cleanup.

## Stale state discovered

### 1. Dead entry in `reactions` dict
`production_reactions.py` line 473 still contained:
```python
"oliabo_signups.personal_signups_hourly": {
    "fix": check_oliabo_pipeline,
    "escalate_after_minutes": 30,
    "description": "Oliabo personal signups below hourly pace",
},
```
This entry will never match a live alert (monitoring removed), but adds clutter.
**Fix**: Removed the dict entry via targeted `old_string`/`new_string` patch.

### 2. Unresolved acknowledged alert in DB
```sql
SELECT count(*) FROM production_alerts
WHERE metric_name = 'personal_signups_hourly' AND resolved = false;
-- Result: 1 (triggered 2026-09-03 01:09:53, acknowledged but never resolved)
```
**Fix**:
```sql
UPDATE production_alerts
SET resolved = true, resolved_at = NOW()
WHERE metric_name = 'personal_signups_hourly' AND resolved = false;
-- Result: UPDATE 1
```

## Procedure (run when a metric is deprecated)

1. **Resolve stale alerts**:
   ```sql
   UPDATE production_alerts
   SET resolved = true, resolved_at = NOW()
   WHERE metric_name = '<removed_metric>' AND resolved = false;
   ```
2. **Remove reaction map entry** from the `reactions` dict in `production_reactions.py`
   (NOT from `reaction_keys` in `show_alerts_and_reactions` — that dict is display-only
   and already omits many entries).
3. **Verify**:
   - `grep -n '<removed_metric>' production_reactions.py` → no matches
   - `SELECT count(*) FROM production_alerts WHERE metric_name = '<removed>' AND resolved = false` → 0
   - `python3 -m py_compile production_reactions.py` → syntax OK
   - `python3 production_reactions.py --dry-run` → no errors

## Notes

- The `reaction_keys` dict in `show_alerts_and_reactions()` (line 550) does NOT need updating
  when deprecating a metric — it already lacks `oliabo_signups.personal_signups_daily` and
  `personal_signups_monthly` entries.
- When ADDING a new reaction, add to BOTH the `reactions` dict AND the `reaction_keys` dict.
