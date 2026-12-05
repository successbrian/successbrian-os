# PostgreSQL Connection Storm — PgBouncer Pool Exhaustion Pattern (Sep 5, 2026)

## Incident Summary

**Date:** Sep 5, 2026 14:50 CDT
**Session:** :30 past the hour ecosystem analysis
**Severity:** CRITICAL (load 43, 42GB swap, 36 active PG connections)

## Symptoms

| Metric | Value | Threshold |
|--------|-------|-----------|
| Load average (1m) | 42.95 | >10 = critical |
| Swap used | 41GB | >10GB = critical |
| Active PG connections | 36 (was 40) | >30 = critical |
| Unnamed pooled connections | 30 | >10 = critical |
| Connection age | 10 min - 12 hours | >10 min = suspicious |

## Root Cause Analysis

### Layer 1: PgBouncer Pool Configuration
- Current config (from postgresql-performance-tuning skill): `default_pool_size = 20`, `max_client_conn = 200`, `max_db_connections = 100`
- Enrichment workers (vera_enricher, msv_scraper, holehe_task_generator, etc.) all connect via PgBouncer port 6432
- Workers running `WITH candidates AS (SELECT p.id, p.first_name || '...` heavy queries
- Pool size 20 insufficient for concurrent enrichment throughput

### Layer 2: Stuck Transactions
- 6 `psql` connections from 02:02 (12+ hours old) in `active` state
- Running orphan email count queries: `SELECT count(*) AS orphan_emails FROM people.emails WHERE person_id NOT IN (SELECT id FROM people.pe...`
- No `statement_timeout` configured → transactions hold connections indefinitely

### Layer 3: Connection Leak in Enrichment Workers
- 30 connections with `application_name = ''` (empty) or `NULL`
- All running similar `WITH candidates AS` pattern
- Likely workers not properly releasing connections back to pool
- Or workers creating new connections per task instead of reusing

## Detection Queries

```sql
-- Find unnamed pooled connections running long
SELECT pid, usename, client_addr, application_name, backend_start, state, left(query, 100)
FROM pg_stat_activity
WHERE (application_name IS NULL OR application_name = '')
  AND state IN ('active', 'idle in transaction')
  AND backend_start < NOW() - INTERVAL '10 minutes'
ORDER BY backend_start;

-- Count by application_name
SELECT application_name, count(*) as cnt
FROM pg_stat_activity
GROUP BY application_name ORDER BY cnt DESC;

-- Check PgBouncer pools (if admin access)
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW POOLS;"
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW STATS;"
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW CLIENTS;"
```

## Fix Applied This Session

```sql
-- Kill stuck connections >2 hours old
SELECT pg_terminate_backend(pid) FROM pg_stat_activity
WHERE backend_start < NOW() - INTERVAL '2 hours'
  AND state IN ('active', 'idle in transaction')
  AND pid != pg_backend_pid();
```
**Result:** 6 connections terminated, active count 40→36. Remaining 30 pooled connections still active.

## Recommended Fixes (Priority Order)

### Fix 1: Increase PgBouncer Pool Size (Immediate)
```ini
# /etc/pgbouncer/pgbouncer.ini
default_pool_size = 50        # was 20
reserve_pool_size = 10        # was 5
max_client_conn = 500         # was 200
max_db_connections = 150      # was 100
```
Then: `sudo systemctl reload pgbouncer`

### Fix 2: Add Statement Timeout (Prevent Stuck Transactions)
```bash
# /etc/postgresql/16/main/conf.d/performance.conf
statement_timeout = '30min'
idle_in_transaction_session_timeout = '10min'
```
Then: `sudo systemctl reload postgresql@16-main`

### Fix 3: Audit Enrichment Workers for Connection Reuse
Check workers (vera_enricher, msv_scraper, holehe_task_generator, maigret_queue_refill) for:
- Using connection pools (psycopg2 pool, SQLAlchemy pool) NOT new connection per task
- Proper `conn.close()` or context managers
- Not leaving transactions open

### Fix 4: Throttle Enrichment Cron Frequency (If Needed)
Current enrichment crons (from crontab):
- `*/5 * * * *` vera_task_generator
- `*/15 * * * *` maigret_queue_refill (REFILL_LIMIT=200)
- `*/5 * * * *` msv_metrics_tracker
- `*/15 * * * *` msv_spotcheck
- `*/15 * * * *` holehe_task_generator watchdog

Consider staggering or reducing frequency if pool can't handle burst.

## Verification After Fix

```bash
# Check pool utilization
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW POOLS;"

# Check active connections
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT count(*) FROM pg_stat_activity WHERE state = 'active';"

# Check load average
uptime

# Check swap
free -h | grep Swap
```

**Target:** Load < 15, Swap < 5GB, Active PG connections < 20, No connections > 10 min old.

## Related Skills

- `postgresql-performance-tuning` — PgBouncer config (Step 3), updated with this pattern
- `ecosystem-orchestration` — :30 analysis procedure, updated with detection queries
- `enrichment-pipeline-management` — Worker connection management

## Related Reference Files

- `references/cron-30-analysis-queries.md` — Updated with connection storm detection
- `references/cron-30-sep05-session-findings.md` — This session's full findings (to be created)

---

## Prevention Checklist

- [ ] `statement_timeout` configured in PostgreSQL
- [ ] `idle_in_transaction_session_timeout` configured
- [ ] PgBouncer `default_pool_size` ≥ 50 for current enrichment load
- [ ] All enrichment workers use connection pooling (not new conn per task)
- [ ] Cron scripts have proper transaction handling (COMMIT/ROLLBACK)
- [ ] Monitoring alert on active connections > 30 for > 5 min
- [ ] Monitoring alert on load average > 20 for > 10 min