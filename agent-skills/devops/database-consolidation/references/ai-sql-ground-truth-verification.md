# Verifying AI-Generated SQL Against Live PostgreSQL Schema

## Trigger

An external LLM (Gemini Pro, Nemotron, another agent like DealsDesk) emits SQL/DDL/DML or architecture claims, and you must execute them against a live DB. Do NOT trust the SQL as written — verify ground truth first.

## Why

Big LLMs without DB access hallucinate column names, index names, unique constraints, even whole tables — confidently. Observed failures (Aug 2026):
- Invented columns: `name`, `description`, `target_price_min/max`, `active`, `architecture_json`, `search_keywords`, `created_by`.
- `ON CONFLICT (name)` against a table whose only unique index is `pkey(id)`.
- Wrong index-name prefixes (wrote `created_date` when the real object is `idx_people_created_date`).
- Treated `people_unified` (a DATABASE) as a schema/table; the hot table is `people.people` (~207M rows).

## Verification checklist (run BEFORE executing any AI SQL)

1. **Real columns:**
   `SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='X' AND table_name='Y' ORDER BY ordinal_position;`
2. **Table shape:** `\d schema.table`
3. **Indexes + uniqueness:**
   `SELECT indexdef FROM pg_indexes WHERE schemaname='X' AND tablename='Y';`
   `SELECT indexrelid::regclass, indisunique FROM pg_index WHERE indrelid='schema.table'::regclass;`
4. **Dry-run the INSERT:** `psql ... -c "BEGIN; <sql> ROLLBACK;"` — confirm `INSERT 0 N` before committing.
5. **Ownership/permissions:** `SELECT tableowner FROM pg_tables WHERE schemaname='X' AND tablename='Y';` — the app user may lack INSERT; use `sudo -u postgres psql` for superuser validation.
6. **`ON CONFLICT (col)` requires a UNIQUE constraint/index on that column.** An ordinary btree index is NOT enough. If none exists, use `WHERE NOT EXISTS (...)` instead.

## Preferred idempotent insert (no unique constraint needed)

```sql
INSERT INTO schema.table (cols...)
SELECT v.* FROM (VALUES (...), (...)) AS v(cols...)
WHERE NOT EXISTS (SELECT 1 FROM schema.table t WHERE t.<key> = v.<key>);
```
Re-runnable and avoids the unique-constraint trap.

## Concrete verified schema facts (ecosystem_central, Aug 2026)

- `people_unified` is a **245 GB DATABASE**, not a schema or table. Hot table = `people.people` (~207M rows, 146 GB total: 71 GB table + 73 GB indexes, 5 INVALID + many duplicate indexes, never autovacuumed).
- `dealsdesk.sourcing_strategies` real columns: `id, category, subcategory, target_items[], local_price_range, resale_price_range, margin_pct, source_platforms[], source_location, flip_strategy, physical_location_required, shipping_possible, priority, status, notes, created_at, updated_at`. NO `name`/`target_price_min/max`/`active`/`search_keywords`. Only unique index = `pkey(id)`.
- `dealsdesk.system_architecture` real columns: `id, question_id, category, question, answer, source, status, priority, created_at, updated_at`. NO `name`/`description`/`architecture_json`.
- `dealsdesk.*` tables are owned by a MIX of roles (`postgres`, `altair`) — NOT `successbrian`. `sourcing_strategies` + `system_architecture` are owned by `altair`. DealsDesk runs as a different role, so INSERT permission is not guaranteed; grant or run as superuser.

## Ownership pattern seen

`successbrian` (peer-auth socket) could not INSERT into `dealsdesk.sourcing_strategies` (owned by `altair`). Validated via `sudo -u postgres psql -d ecosystem_central -c "BEGIN; <sql> ROLLBACK;"` → `INSERT 0 6` confirmed correct, then rolled back.
