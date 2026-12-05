# Pipeline Query Timeout Handling — Updated Jul 10, 2026

## Root Cause
The `people.pipelines` table at 406K+ rows (oliabo_atlanta) has no composite index on `(pipeline, status, person_id)`. JOIN queries across pipelines × people × emails consistently time out at 30s+.

## Safe Queries (Verified Working at 406K Rows)
```sql
-- Total pipeline count (single table, always fast)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
-- Status breakdown (single table, always fast)
SELECT status, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta' GROUP BY status ORDER BY status;
-- Events (small table, always fast)
SELECT id, event_name, event_date, city, state, is_active FROM people.events WHERE pipeline = 'oliabo_atlanta' ORDER BY event_date;
```

## Script Updates (Jul 10, 2026)

### a2a-atlanta-cycle.py — rewritten Phase 4
- Replaced `pg()` (crash-on-timeout) with `pg_safe()` returning `None` on timeout
- Uses simple single-table queries that work at any pipeline size
- Script never crashes on pipeline query timeout — reports partial data

### post-cycle-check.py — new content (was a broken reference)
- Previously listed but had no loadable content
- Now has working fallback: fleet check → heartbeat → poll → ack → report send
- Uses single-key `text_content` payload hub-safe pattern
