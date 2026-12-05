# Ecosystem Assessment Query Pattern (2026-11-05)

When running the 6-question ecosystem assessment, follow this sequence. Every session assumes table/column names from memory/SOUL.md and fails — ALWAYS verify first.

## Step 1: Discover Tables
```
psql -h /var/run/postgresql -d <dbname> -c "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog', 'information_schema') ORDER BY table_schema, table_name"
```
Repeat for all 3 databases: `altair`, `ecosystem_central`, `people_unified`.

## Step 2: Discover Column Names
For every table you intend to query:
```
psql -h /var/run/postgresql -d <dbname> -c "SELECT column_name::text, data_type::text, is_nullable::text FROM information_schema.columns WHERE table_schema='<schema>' AND table_name='<table>' ORDER BY ordinal_position"
```

## Step 3: Execute Targeted Queries
Run all independent queries in parallel via `execute_code`. Group by database.

## Step 4: Execute 90%+ Fixes
- Archive stale `content_queue` items: `UPDATE altair.content_queue SET status = 'archived_stale' WHERE status IN ('for_blog_lead_review', 'drafted') AND created_at < NOW() - INTERVAL '7 days'`
- Any other deterministic cleanup per skill rules

## Step 5: Write Results
- Second brain: INSERT with required `topic` column
- Knowledge bridge: INSERT with required `event_type` column
- Both require `'.replace("'", "''")` for SQL escaping

## Key Pitfalls
- Cross-DB queries fail: `SELECT ... FROM ecosystem_central.public.table` errors with "cross-database references are not implemented". Use separate `psql -d <db>` connections.
- `systemctl status svc` unreliable in cron (returns "UNKNOWN (exit=1)" even for running services). Use `systemctl is-active svc.service` instead.
- Table names collide: `content_queue` exists in BOTH `altair.altair` and `ecosystem_central.altair` with different schemas. Always specify the full path.
- Recheck registry: uses `last_verified_at` for staleness, NOT `expires_at` or `due_date`.
- Service `hermes-gateway.service` was found FAILED in this session — check it specifically.
