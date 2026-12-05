# Monitoring Meta-Stall Pattern

## Observed: Sep 11–18, 2026 (7+ days)

### Root Cause
The `pipeline_health` table was dropped from the `altair` public schema. The cron job that writes to `pipeline_health` continued to "run" but had no table to write to, producing no entries. This caused:
1. No entries in `pipeline_health` → monitoring appears healthy by default
2. `monitoring_system_health` entries became stale (no new check results)
3. No automated alert fired — the monitoring system itself was the failure point

### Cascade Timeline
- **Sep 11**: `pipeline_health` table dropped/missing; cron timer continues firing but produces no DB entries
- **Sep 11–18**: `monitoring_system_health` entries stop appearing (latest entry ages from 0 to 7+ days)
- **Sep 16**: First manual detection via `monitoring_system_health` staleness check (entry showed 442min stale)
- **Sep 17**: Multiple A2A escalations to meghan-alpha confirming the stall
- **Sep 18 07:13**: Latest entry at 07:13 CDT — 5h51m stale at time of next check
- **Sep 18 13:04**: Health check re-run, confirmed tables still missing, new entry logged

### Contributing Factors
1. **4 tables dropped simultaneously**: production_hourly, pipeline_throughput, pipeline_health, velocity_events — schema-level failure, not cron
2. **No existence check before query**: The cron job doesn't verify table existence before attempting to query/write it
3. **Self-reinforcing**: Monitor checks → table missing → no entry → monitor appears stale → no escalation triggers
4. **Vera enricher also unsupervised**: systemd-inactive PID running, dies on reboot

### Detection SQL (add to cron as safety net)
```sql
-- Run BEFORE the main health check writes
SELECT COUNT(*) FROM information_schema.tables WHERE table_name IN (
  'production_hourly', 'pipeline_throughput', 'pipeline_health', 'velocity_events'
);
-- Expected: 4. If < 4, schema is broken — escalate immediately.
```

### Resolution
1. Recreate `pipeline_health` table (schema restore from backup or manual CREATE)
2. Recreate `production_hourly`, `pipeline_throughput`, `velocity_events` if also missing
3. Verify cron entries exist: `grep -r "pipeline_healthcheck" /etc/cron.d/ /etc/crontab /var/spool/cron/`
4. Run health check manually to confirm entries are being written
5. Verify monitoring_system_health receives new entries within 30min

### Lessons
- Monitoring tables existing is a prerequisite for monitoring to work — check existence BEFORE checking staleness
- A cron job that "runs successfully" but writes to a missing table is a silent failure
- Always verify the target table exists before diagnosing why it's empty
