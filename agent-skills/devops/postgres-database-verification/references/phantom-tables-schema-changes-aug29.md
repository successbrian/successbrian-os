# Phantom Tables + Schema Discovery Pitfalls (Aug 29, 2026)

## Phantom Tables: `\dt` lies, `information_schema` tells truth

**The problem:** `psql \dt` reads `pg_class` directly and lists tables that may have been dropped, are failed-migration remnants, or are temporary objects not cleaned up. A table can appear in `\dt` output but return zero rows from `information_schema.tables` — meaning it CANNOT be queried.

**The case:** `lead_scraper.public.obituary_raw` appeared in `\dt` output but `SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name='obituary_raw')` returned `false`. The table was a phantom from a failed migration.

**The fix — authoritative table existence check:**
```sql
-- ALWAYS use this as the authoritative existence test, NOT \dt
SELECT EXISTS(
    SELECT 1 FROM information_schema.tables 
    WHERE table_schema = 'public' 
    AND table_name = 'obituary_raw'
);
-- Returns true/false — no ambiguity
```

**When to use:** Every time a documented table returns "relation does not exist." Don't just change the schema in the FROM clause — run the `information_schema` check first across all schemas:

```sql
-- Find which schema actually contains the table
SELECT table_schema 
FROM information_schema.tables 
WHERE table_name = 'tablename';
```

## Schema Changes Between Databases

**The problem:** Table schema locations can silently change during migrations. `money_flow` was documented in `ecosystem_central.altair.money_flow` but actually lives in `ecosystem_central.public.money_flow`. Simply changing the FROM clause to `public.money_flow` works, but you need to discover the correct schema first.

**Discovery recipe:**
```sql
-- Across ALL schemas in a database:
SELECT table_schema, table_name 
FROM information_schema.tables 
WHERE table_name = 'money_flow';

-- Across ALL databases on the instance (run against postgres db):
SELECT table_catalog, table_schema, table_name 
FROM information_schema.tables 
WHERE table_name = 'money_flow';
```

## pg_class.reltuples Is Unreliable

**The problem:** `SELECT reltuples::bigint FROM pg_class WHERE relname = 'tablename'` returned 0 for `obituary_raw` which had millions of rows (confirmed by timing out on `SELECT count(*)`).

**Why it fails:** PostgreSQL's tuple counter (`reltuples`) drifts and is not synchronized on every INSERT/DELETE. It's updated by autovacuum and during VACUUM/ANALYZE operations, not continuously. For small-to-medium tables, post-migration state, or heavily-written tables, it can be wildly wrong.

**Safe estimation strategy:**
1. Confirm table exists via `information_schema.tables` (never skip this)
2. Try `SELECT count(*)` with a 30s timeout
3. If timeout: use `pg_class.reltuples` only as a secondary signal, not primary
4. If table has ~millions of rows and `count(*)` times out: sample a range (`SELECT id FROM table WHERE id BETWEEN X AND Y`) and extrapolate

```sql
-- Reliable alternative when count(*) times out on large tables:
-- Sample 1000 rows and extrapolate
SELECT 
    (SELECT count(*) FROM table WHERE id BETWEEN 1 AND 10000) * 
    (SELECT reltuples::bigint / 10000 FROM pg_class WHERE relname = 'table')
AS estimated_total;
```

## The Full Discovery Sequence

When approaching an unfamiliar database or verifying a documented table:

```bash
# Step 1: Confirm table exists (authoritative)
psql -d <db> -c "SELECT EXISTS(
    SELECT 1 FROM information_schema.tables 
    WHERE table_schema = 'public' 
    AND table_name = 'obituary_raw'
);"

# Step 2: If it exists, find its schema
psql -d <db> -c "SELECT table_schema 
FROM information_schema.tables 
WHERE table_name = 'tablename';"

# Step 3: List its columns
psql -d <db> -c "\d schema.tablename"

# Step 4: Get row count (with timeout handling)
psql -d <db> -t -c "SELECT count(*) FROM schema.tablename;" &
sleep 5 && kill $! 2>/dev/null
# If still running after 5s, the table is large — use sampling
```

## Reference Case

- **Date:** Aug 29, 2026
- **Table:** `lead_scraper.public.obituary_raw`
- **Symptom:** `\dt` listed the table; `SELECT count(*)` timed out; `SELECT reltuples` returned 0; `information_schema.tables` returned `false`
- **Resolution:** Table confirmed phantom — removed from QLoRA training plan
- **Lesson:** `\dt` → `information_schema.tables` confirmation → column inspection is the mandatory sequence, in that order. Never trust `\dt` alone for existence.
