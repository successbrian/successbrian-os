# Pipeline Pulse Monitor

Added Jul 28, 2026. 30-minute automated pipeline health checks that detect failures and auto-create SBOS goals.

## Script: `/home/successbrian/scripts/pipeline_pulse.py`

Runs from system crontab every 30 minutes.

## Checks Performed

1. **SearXNG Throughput** — completions/hr, failures/hr, pending backlog, in-progress count
2. **Counter Freshness** — are pipeline_counters updating or stale?
3. **Task Velocity** — is pending growing faster than completions?

## Alert Thresholds

| Condition | Threshold | Alert Level |
|-----------|-----------|-------------|
| Zero completions in 1 hour | 0 | CRITICAL |
| Low throughput | < 10/hr | HIGH |
| High failure rate | > 30% | HIGH |
| Counter stale | > 4 hours | HIGH |
| Pending growing, zero completing | Any | CRITICAL |

## Auto-Goal Creation

Every alert automatically creates a goal in `ecosystem_central.public.goals`:
- CRITICAL alerts → critical goals
- HIGH alerts → high goals
- Source: `pipeline_pulse_monitor`
- Created by: `altair`

The orchestrator picks these up in the next cycle → project → task → CrewAI fixer.

## Diagnostic Query — Pipeline State at a Glance

```sql
SELECT 
  count(*) FILTER (WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '1 hour') AS done_1h,
  count(*) FILTER (WHERE status = 'failed' AND created_at > NOW() - INTERVAL '1 hour') AS failed_1h,
  count(*) FILTER (WHERE status = 'pending') AS pending,
  count(*) FILTER (WHERE status = 'in_progress') AS in_progress,
  count(*) AS total
FROM people.tasks;
```
