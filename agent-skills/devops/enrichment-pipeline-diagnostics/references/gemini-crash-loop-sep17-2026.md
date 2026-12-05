# gemini-enrichment Crash Loop — Sep 17, 2026

## Incident Summary

gemini-enrichment.service entered a crash loop lasting ~57 minutes (16:10–17:02 CDT), with 13 systemd restart attempts. Root cause: **Postgres service restart at 16:05:48**, not a gemini-enrichment bug.

## Timeline

| Time (CDT) | Event |
|------------|-------|
| 16:05:48 | postgresql.service deactivated (stopped) |
| 16:05:53 | postgresql.service started (5s restart) |
| 16:10:07 | First gemini-enrichment ERROR in monitor log — crash loop begins |
| 16:10–17:00 | Monitor attempts restart ~10 times, all fail (service can't connect to DB) |
| 17:00:07 | Last monitor-attempted restart fails |
| 17:02:10–17:02:42 | gemini-enrichment own Restart=on-failure keeps trying, then succeeds |
| 17:02:41 | gemini-enrichment connects successfully, running since |
| 18:01:17 | Enrichment service monitor run: all healthy, 0 restarts |

## Error Pattern

```
psycopg2.OperationalError: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory
Is the server running locally and accepting connections on that socket?
```

## Why the Monitor Couldn't Fix It

The enrichment-service-monitor correctly detected gemini-enrichment was inactive and tried `sudo systemctl reset-failed + sudo systemctl start`. But the service kept crashing because **the DB wasn't available** — restart loops are futile when the root cause is infrastructure. The monitor exhausted its 3-attempt-per-service limit and would have escalated to Brian if the pattern continued.

## Diagnostic Commands for Future Sessions

```bash
# 1. Check if Postgres is the culprit
systemctl is-active postgresql
journalctl --unit=postgresql --since "16:00" --until "17:10" --no-pager

# 2. Check service crash details
journalctl --unit=gemini-enrichment.service --since "16:00" --until "17:10" --no-pager

# 3. Verify DB socket is accepting connections
ls -la /var/run/postgresql/.s.PGSQL.6432
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT 1;"
```

## Key Insight

**When enrichment services crash-loop in clusters, check Postgres first.** A 5-second Postgres restart can cascade into 57+ minutes of enrichment service failure. The enrichment-service-monitor's per-service restart logic can't resolve infrastructure-level failures — it needs the DB up to function.

The service's `Restart=on-failure` with systemd eventually recovered it once Postgres stabilized, but the enrichment-service-monitor's restarts during that window were wasted effort.

## Current State

- gemini-enrichment.service: active (running since 17:02:41, stable)
- postgresql.service: active
- All 63 enrichment services healthy as of 18:01 CDT
