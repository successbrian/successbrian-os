# Idle-Transaction Session Termination

## Problem
`pg_stat_activity` shows sessions in `idle in transaction` state — an open transaction (often a `SELECT`) that has finished executing but never committed/rolled back. These hold connection slots, locks, and memory while doing zero useful work.

## When to Apply
- During routine ecosystem health checks (:30 cron analysis)
- When DB connections are scarce (check `SELECT count(*) FROM pg_stat_activity WHERE state = 'idle in transaction'`)
- Before resource-intensive operations that need all connections

## Safe-to-Kill Criteria (80%+ confidence)
- **Read-only queries**: `SELECT ... FROM people.people WHERE id = ...` — safe to terminate immediately
- **Age < 60 seconds**: likely a quick lookup that forgot to close the cursor
- **No pending DML**: verify via `query` column — if it ends with `SELECT`, no writes are in flight

## Unsafe to Kill
- `state = 'idle in transaction'` with queries doing `UPDATE/INSERT/DELETE` — may leave data inconsistent
- `state = 'active'` with long-running queries — diagnose first, don't terminate
- Replication/backup backends — never terminate these

## Procedure
```sql
-- 1. Identify idle-in-transaction sessions
SELECT pid, state, query, now() - xact_start as duration
FROM pg_stat_activity
WHERE state = 'idle in transaction' AND backend_type = 'client backend'
ORDER BY duration DESC;

-- 2. Verify they're safe (read-only, short duration)
-- Check the 'query' column for SELECT-only and duration < threshold

-- 3. Terminate
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle in transaction' AND backend_type = 'client backend'
AND pid NOT IN (SELECT pg_backend_pid());  -- don't kill yourself

-- 4. Verify
SELECT COUNT(*) FROM pg_stat_activity WHERE state = 'idle in transaction';
-- Should return 0 (or only new sessions from your own queries)
```

## Real Session Example (Sep 16 2026)
5 sessions in `people_unified` (PIDs 34809, 36980, 21351 + 2 more). All were `SELECT first_name, last_name, city, state FROM people.people WHERE id = ...` — read-only lookups on hot table. All killed in one query, verified 0 remaining within 30 seconds.

## Root Cause Pattern
Idle-in-transaction clusters often come from enrichment scripts (Vera, MSV, Holehe) that open a connection per record but don't properly close cursors after reads. If you see the same pattern recurring, the script fix is better than the termination.
