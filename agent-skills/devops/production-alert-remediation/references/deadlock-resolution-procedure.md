# PostgreSQL Deadlock Resolution — Procedure & Case Study

## Case Study: Sep 17 2026 — Vera_enricher Deadlock

**Symptom**: `vera_enricher.service` crashed with `subprocess.TimeoutExpired` after 120s psql UPDATE timeout.

**Root Cause**: Two concurrent UPDATE queries on `people.people WHERE id=1541401` entered deadlock:
- PID 16330: running 8+ minutes, waiting on `transactionid` lock
- PID 36294: running 2:51, waiting on `tuple` lock

**Resolution**: `sudo kill -9 36294` (younger PID, less work lost). DB entered recovery mode, recovered in ~20s. Also killed 5 stuck `COUNT(*)` queries (42+ sec each).

### Diagnostic Commands

```bash
# Find blocking sessions
sudo -u postgres psql -h 127.0.0.1 -d people_unified \
  -c "SELECT pid, state, wait_event_type, wait_event, now() - xact_start AS duration 
      FROM pg_stat_activity 
      WHERE state = 'active' AND now() - xact_start > interval '30 seconds' 
      ORDER BY duration DESC;"

# Check lock types
sudo -u postgres psql -h 127.0.0.1 -d people_unified \
  -c "SELECT pid, state, wait_event_type, wait_event FROM pg_stat_activity WHERE pid IN (<pid1>, <pid2>);"

# Find lock waits (blocking sessions)
sudo -u postgres psql -h 127.0.0.1 -d people_unified \
  -c "SELECT blocked_activity.pid AS blocked_pid, blocked_activity.query,
         blocking_activity.pid AS blocking_pid, blocking_activity.query,
         blocked_activity.wait_event_type, blocked_activity.wait_event
      FROM pg_stat_activity blocked_activity
      JOIN pg_locks blocked_locks ON blocked_activity.pid = blocked_locks.pid
      JOIN pg_stat_activity blocking_activity ON blocking_activity.pid = blocked_locks.pid
      JOIN pg_locks blocking_locks ON blocking_locks.locktype = blocked_locks.locktype
      WHERE blocked_locks.granted = false AND blocking_locks.granted = true;"

# Kill the younger/blocking process
sudo kill -9 <pid>
```

### Resolution Steps

1. **Detect**: Check `pg_stat_activity` for sessions waiting on `Lock` events
2. **Identify**: Two UPDATEs on same row → one waits on `transactionid`, other on `tuple` — deadlock
3. **Kill**: `sudo kill -9 <younger_pid>` first (less work lost)
4. **Recover**: DB enters recovery mode, recovers in ~20s
5. **Verify**: Re-run pg_stat_activity — no long-running blocked sessions

### Root Cause Prevention

- Add application-level advisory locks (`pg_advisory_xact_lock`) to prevent concurrent updates to same record
- Use `SELECT ... FOR NO KEY UPDATE` for row-level locking in Python workers
- Add `statement_timeout=60s` to worker DB connections — fail fast rather than 120s timeout

---

## Dead Tuple Bloat Detection

After resolving DB-related service crashes, always check for table bloat:

```sql
SELECT relname, n_dead_tup, last_autovacuum, n_live_tup,
  ROUND(n_dead_tup::numeric/nullif(n_live_tup,0)*100, 2) AS dead_pct
FROM pg_stat_user_tables
WHERE n_dead_tup > 50000 ORDER BY dead_pct DESC;
```

**Sep 17 findings**: tasks 68% dead, emails 5%, pipelines 2%, personal_connections 3%, phones 0.6%.

**Action thresholds**:
- **10-20%**: Schedule VACUUM ANALYZE in next maintenance window
- **20-50%**: VACUUM ANALYZE within 24h
- **>50%**: VACUUM ANALYZE immediately (query timeouts likely)
- **Never autvacuumed**: Investigate — autovacuum may be disabled

### VACUUM Command

```sql
VACUUM ANALYZE people.people;
VACUUM ANALYZE tasks;
VACUUM ANALYZE emails;
VACUUM ANALYZE pipelines;
VACUUM ANALYZE personal_connections;
VACUUM ANALYZE phones;
```

---

## Monitor Gap: Return Value Handling

**Pattern**: Monitoring scripts that return `-1` on DB error will SKIP restarting genuinely failed services.

**Root cause**: `should_restart_service()` checks `if pending_vera > 0`. When `get_pending_tasks_for_service()` returns `-1` on psycopg2 exception, `-1 > 0` is False → "Service inactive by design" → SKIP.

**Fix**: Any monitoring function returning -1 on error should be treated as "unknown → worst case → restart".

```python
# BAD: skips restart on DB error
if pending_vera > 0:
    return True, "Pending tasks exist"
else:
    return False, "No pending tasks"

# GOOD: restart on error/unknown
if pending_vera == -1:
    return True, "Cannot determine — restarting (DB query returned unknown)"
elif pending_vera > 0:
    return True, f"Pending tasks exist: {pending_vera}"
else:
    return False, "No pending tasks"
```
