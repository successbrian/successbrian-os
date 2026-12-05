# Evidence-First Pipeline Health Checks

## Trigger

Use for cron or daily checks that refresh ecosystem metrics, inspect database freshness and throughput, verify processes, log findings, and escalate exceptions.

## Procedure

1. **Run the requested refresh exactly.** Record the command, exit status, completion marker, and raw output. A successful aggregator run with zero streams is an activity result, not proof that execution failed.
2. **Discover the live schema before SQL.** Use `information_schema.columns` and `pg_tables` for the exact database/schema. Do not trust remembered column names or examples from another deployment.
3. **Collect evidence by layer:**
   - `monitoring_system_health`: count rows older than the freshness threshold and report the newest `checked_at`.
   - `production_hourly`: report the latest `recorded_at`, rows in the required window, and any alerting metrics.
   - `pipeline_throughput`: report latest snapshots, pending/in-progress counts, hourly actuals, completion/failure counts, and trend direction.
   - `pipeline_health`: report both the latest check and a rolling error count; a quiet latest row does not erase recent errors.
   - Processes: record PID, start age, CPU, state, and command, then correlate them with queue depth and throughput.
   - `velocity_events`: report the maximum timestamp and age; warn when the age exceeds 30 days.
4. **Interpret evidence, not process presence alone.** A running process at 0% CPU with a large backlog and null/zero throughput is idle or stalled. `on_track=true` with a very large backlog is still a capacity risk and should be reported separately.
5. **Log each finding.** Insert one row per check into `public.monitoring_system_health` with a stable `system_name`, explicit status/value/threshold/message, and `checked_at=NOW()`. Re-query the inserted rows to verify the write.
6. **Escalate verified issues.** Send an A2A `message/send` request with both `from` and `agentId`, verify `result.sent=true` and capture the message ID, then log the escalation result. If A2A fails, use the live-schema-verified `public.knowledge_bridge` fallback.
7. **Report deltas and exceptions.** Do not describe a zero-output run as a successful business result, and do not report all systems nominal when freshness, backlog, or cron-error evidence is stale.

## Reusable SQL shapes

```sql
-- Replace table/column names only after live schema discovery.
SELECT COUNT(*) AS stale_rows,
       MAX(checked_at) AS newest_check
FROM public.monitoring_system_health
WHERE checked_at < NOW() - INTERVAL '30 minutes';

SELECT pipeline_name, metric_name, metric_value, recorded_at,
       alert_triggered, alert_severity
FROM public.production_hourly
ORDER BY recorded_at DESC
LIMIT 20;

SELECT pipeline_name, snapshot_at, pending_count, in_progress_count,
       hourly_actual_last1h, on_track, completed_today, failed_today
FROM public.pipeline_throughput
ORDER BY snapshot_at DESC
LIMIT 20;

SELECT stream, MAX(timestamp) AS latest_event,
       NOW() - MAX(timestamp) AS age
FROM public.velocity_events
GROUP BY stream
ORDER BY age DESC;
```

## Sep 11, 2026 validation

The exact daily velocity refresh completed successfully, but all four observed streams returned zero entered/qualified/flipped events and $0 profit. The evidence set also showed 1,492 stale monitoring rows, no production rows in the last two hours, a large MSV enrichment backlog with null hourly actual, 29 pipeline-health error rows in 24 hours, aged/0%-CPU enrichment processes, and velocity events 62.1 days stale. The correct response was to log the individual findings and escalate the combined exception rather than treating process presence or a zero-row latest health row as healthy.
