# PostgreSQL DELETE Lock Contention Debugging — Aug 29 2026

## Symptom
DELETE operations on large tables (e.g. `people.emails` with 7.6M rows) time out
after 720s with no error — connection terminated by timeout, no PostgreSQL error.

## Root Cause
**Lock contention from competing processes**, not slow query execution. Multiple
concurrent DELETE sessions create cascading lock waits. Each session holds locks
that block others, causing effective wait time to grow exponentially.

## Diagnosis

### Step 1: Measure actual query speed
```sql
EXPLAIN (ANALYZE, BUFFERS) DELETE FROM people.emails WHERE id IN (...);
```
If this completes in <100ms, the query plan is fine — the timeout is lock contention.

### Step 2: Check competing processes
```sql
SELECT pid, wait_event_type, wait_event, state, substring(query, 1, 80) AS query
FROM pg_stat_activity
WHERE datname = 'people_unified' AND state != 'idle' AND pid != pg_backend_pid();
```

### Step 3: Check long-running transactions
```sql
SELECT pid, xact_start, query_start, substring(query, 1, 60) AS query
FROM pg_stat_activity
WHERE state = 'idle in transaction' AND now() - xact_start > interval '5 minutes';
```

## Fix

### Step 1: Kill ALL competing processes
```sql
SELECT pg_terminate_backend(pid) FROM pg_stat_activity
WHERE query ILIKE '%DELETE%' AND state != 'idle' AND pid != pg_backend_pid();
```

### Step 2: Single-transaction multi-FK cleanup
```sql
BEGIN;
CREATE TEMP TABLE cleanup_ids AS
SELECT id FROM people.people WHERE source = 'forex-scout' AND (<conditions>);

-- Delete from ALL 26 FK tables (children first)
DELETE FROM people.tasks WHERE person_id IN (SELECT id FROM cleanup_ids);
DELETE FROM people.pipelines WHERE person_id IN (SELECT id FROM cleanup_ids);
DELETE FROM people.personal_connections WHERE person_id IN (SELECT id FROM cleanup_ids);
DELETE FROM people.phones WHERE person_id IN (SELECT id FROM cleanup_ids);
DELETE FROM people.emails WHERE person_id IN (SELECT id FROM cleanup_ids);
-- ... (all 26 FK tables)

DELETE FROM people.people WHERE id IN (SELECT id FROM cleanup_ids);
DELETE FROM people.emails WHERE source='forex-scout'
  AND person_id NOT IN (SELECT id FROM people.people WHERE source='forex-scout');
COMMIT;
```

### Step 3: If FK violation (race condition)
Another agent inserted a new FK record between child-table DELETEs and parent DELETE.
Retry the affected FK table + parent DELETE in a new single transaction.

## FK Discovery Query
```sql
SELECT conrelid::regclass AS table_name, conname AS constraint_name
FROM pg_constraint
WHERE confrelid = 'people.people'::regclass AND contype='f'
ORDER BY table_name;
```

## Key Tables (people_unified, Aug 2026)
| Table | Rows | person_id indexed? |
|-------|------|-------------------|
| people.emails | 7.6M (505K dead) | Yes: idx_emails_person |
| people.pipelines | 12.6M | Yes: idx_pipe_person |
| people.email_tracking | 633K | Yes: idx_et_email |
| people.invitation_tracking | 2K | NO |
| people.tasks | 50K | Yes |

## Pitfalls
- Don't retry cleanup in a loop — each failed attempt spawns a new competing process
- Don't skip FK tables — with 26 constraints, missing 1 causes FK violation
- Don't run during peak hours — long-running SBOS SELECTs (5+ hrs) compete for IO
- After bulk deletes: `SELECT setval('people.people_id_seq', (SELECT MAX(id)+1 FROM people.people));`
