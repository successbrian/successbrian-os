# FDW Performance Pitfalls

## The Problem

FDW (Foreign Data Wrapper) tables in PostgreSQL are remote tables — they don't exist locally. When you run a query against an FDW table, PostgreSQL sends the query to the remote server, which must execute it. For large tables (211M+ rows), this causes timeouts.

## Symptoms

- `SELECT COUNT(*) FROM public.people` times out at 300s
- `SELECT COUNT(*) FROM public.people WHERE condition` times out
- `SELECT source, COUNT(*) FROM public.people GROUP BY source` times out
- Any query with WHERE clause on FDW table may timeout

## Diagnosis

```sql
-- Check if a table is FDW
SELECT srvname, srvprovider
FROM pg_foreign_table ft
JOIN pg_foreign_server fs ON ft.ftserver = fs.oid
WHERE ftrelid = 'public.people'::regclass;
```

```sql
-- Check what server it points to
SELECT srvname, srvtype, srvversion
FROM pg_foreign_server
WHERE oid = (SELECT ftserver FROM pg_foreign_table WHERE ftrelid = 'public.people'::regclass);
```

## Workarounds (Fast)

### 1. pg_stat_user_tables (live estimates)

```sql
SELECT relname, n_live_tup, last_vacuum, last_analyze
FROM pg_stat_user_tables
WHERE relname = 'people';
```

- **Fast**: local metadata, instant
- **Caveat**: n_live_tup is an estimate, may be stale if not analyzed recently
- **Best for**: getting approximate counts without blocking

### 2. pg_class.reltuples (row count estimates)

```sql
SELECT reltuples::bigint
FROM pg_class
WHERE relname = 'people';
```

- **Fast**: local metadata, instant
- **Caveat**: can return -1 for FDW tables (PostgreSQL limitation)
- **Best for**: quick sanity checks

### 3. LIMIT + EXISTS (for existence checks)

```sql
-- Instead of: SELECT COUNT(*) FROM public.people WHERE email IS NOT NULL
-- Use: SELECT EXISTS (SELECT 1 FROM public.people WHERE email IS NOT NULL LIMIT 1)
```

- **Fast**: stops after first match
- **Best for**: "does any record exist?" questions

### 4. Query local tables instead

`public.people_people` (35 rows) is a local table in ecosystem_central. Use it for small-scale work. `people_unified.people.people` (47 rows) is another local table. Use it when you need small sample data.

## What NOT to Do

- NEVER run `COUNT(*)` on FDW tables in production — it will block
- NEVER run `WHERE` aggregation on FDW tables without EXPLAIN ANALYZE first
- NEVER assume `pg_stat_user_tables` is accurate for FDW tables (n_live_tup may be -1 or stale)

## Reference: Current System (Oct 26 CDT)

- `public.people` in `ecosystem_central`: FDW → `people_unified` server (people.people), 211M+ rows, FDW timeout
- `public.people_people` in `ecosystem_central`: Local table, 47 rows, UUID PK, direct email/phone/occupation columns
- `public.people_people` in `people_unified`: Local table, 47 rows, integer PK, separate lookup tables for emails/occupations
- `public.people_preferred_queue`: Local table, 0 rows, for auto-purchase of organizations (NOT enrichment)
