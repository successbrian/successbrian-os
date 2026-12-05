# Pipeline Health Monitoring Patterns

Three critical monitoring patterns discovered during the Sep 16 2026 pipeline health check.

## 1. Velocity Events Staleness = Pipeline Death Canary

**velocity_events is the earliest, most reliable signal of total pipeline death.** When ALL streams show events older than 30 days simultaneously, the revenue pipeline is completely dead — don't waste time diagnosing individual sources.

### Severity Thresholds
- **Warning**: Any stream >14 days stale
- **Critical**: Any stream >30 days stale
- **Emergency**: ALL streams >30 days stale (complete data halt)

### Query — Check Staleness Across All Streams
```sql
SELECT stream, COUNT(*) as total, MAX(timestamp) as latest,
       EXTRACT(EPOCH FROM (NOW() - MAX(timestamp))/86400) as days_stale
FROM velocity_events
GROUP BY stream ORDER BY days_stale DESC;
```

### Diagnostic Decision Tree (from Cycle #1177 case study)
When ALL sources return 0/0 simultaneously:
1. **Check velocity_events staleness FIRST** — if all streams >30 days, it's a systemic issue
2. Check `velocity_aggregator.py` SQL filters (specifically `SQL_FREE_EMAIL_FILTER`)
3. Only AFTER confirming velocity_events is current, check individual source quality

### What "Emergency" Looks Like (Sep 16 2026)
- affiliate: 17 events, latest 2026-07-11, 67.5 days stale
- content: 3 events, latest 2026-07-10, 68.5 days stale
- real_estate: 3 events, latest 2026-07-11, 67.5 days stale
- training: 2 events, latest 2026-07-08, 70.5 days stale
- velocity_aggregator also returns 0/0/0/$0 — but this is a SYMPTOM, not the root cause

## 2. Monitoring Self-Staleness

**monitoring_system_health can become stale when the system is unhealthy.** The monitor itself stops receiving updates, so a recent monitoring entry does NOT prove the system is healthy.

### Check — Is the Monitor Stale?
```sql
SELECT checked_at,
       EXTRACT(EPOCH FROM (NOW() - checked_at)/60) as minutes_ago
FROM monitoring_system_health
ORDER BY checked_at DESC LIMIT 1;
```
- If >30 minutes ago → the monitor itself needs attention
- If >60 minutes ago → critical, monitoring is unreliable

### Pattern — Cascading Failure
1. Pipeline stalls → velocity_events go stale
2. Monitor can't write updates → monitoring_system_health goes stale
3. Both appear broken simultaneously — fix the pipeline first, then verify monitor

## 3. Pipeline Health Cron Silent Failure

**The cron timer can fire but create no entries.** This is distinct from "cron isn't running" — the timer triggers, but the trigger/function is broken and silently fails to insert.

### Check — Is pipeline_health Cron Producing Entries?
```sql
SELECT check_time, total_new_names, sources_active, sources_error
FROM pipeline_health
ORDER BY check_time DESC LIMIT 10;
```
- If latest entry is >1 day old → cron is stalled
- If sources_error > 0 consistently across many entries → persistent source failures

### What Silent Failure Looks Like (Sep 11-16 2026)
- Timer fired at 06:30 CDT on Sep 16 but NO new entries created
- Last actual entry: Sep 11 12:55 (5 days stale)
- sources_error=2 persistent across all 10 historical hourly checks on Sep 11
- total_new_names dropped from 227 to 50 during the last active period

### Resolution
1. Check if the cron job is actually scheduled (systemd timer or pg_cron)
2. Check if the trigger/function that inserts rows is broken
3. Check sources_error count — persistent errors indicate the cron IS running but failing
4. Compare with other tables — if only pipeline_health is stale, the issue is table-specific
