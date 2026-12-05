# DDL dry-run via TEMP tables — validate a schema draft with zero persistence

Discovered Sep 15 2026 while drafting the multi-tenant content-engine schema
(`/home/successbrian/content-engine/schema.sql`). Needed to validate a large DDL
file (8 tables, 35 indexes, 13 FKs, 12 CHECKs, IDENTITY columns) WITHOUT touching
any live database — and the session had no `createdb`/superuser privilege and no
SQL parser library installed.

## Technique

Rewrite `CREATE TABLE` → `CREATE TEMP TABLE` and apply + verify in a SINGLE psql
session. Temp tables are per-session and auto-drop on disconnect, so nothing
persists in any live database.

```bash
# 1. Rewrite to TEMP tables
sed 's/CREATE TABLE IF NOT EXISTS/CREATE TEMP TABLE IF NOT EXISTS/g' schema.sql > /tmp/schema_temp.sql

# 2. Apply + verify in ONE psql invocation (stack all -f/-c flags)
psql -h 127.0.0.1 -U successbrian -d postgres -v ON_ERROR_STOP=1 -q -t -A \
  -f /tmp/schema_temp.sql \
  -c "SELECT 'TABLES='||count(*) FROM pg_class WHERE relpersistence='t' AND relkind='r';" \
  -c "SELECT 'INDEXES='||count(*) FROM pg_class WHERE relpersistence='t' AND relkind='i';" \
  -c "SELECT 'FKS='||count(*) FROM pg_constraint WHERE contype='f' AND conrelid IN (SELECT oid FROM pg_class WHERE relpersistence='t' AND relkind='r');" \
  -c "SELECT 'CHECKS='||count(*) FROM pg_constraint WHERE contype='c' AND conrelid IN (SELECT oid FROM pg_class WHERE relpersistence='t' AND relkind='r');"
```

Expected success output (from the real run):

```
APPLY_OK
TABLES=8
INDEXES=35
FKS=13
CHECKS=12
VERIFIED
```

This proves the DDL is syntactically valid and that `GENERATED ... AS IDENTITY`,
CHECK constraints, UNIQUE constraints, and cross-table REFERENCES all resolve —
with zero persistent state.

## Gotchas

- **Temp tables are SESSION-scoped.** Each separate `psql` invocation is a NEW
  session. Running `-f schema.sql` in one call and `-c "SELECT count(*)"` in the
  next reports **0 temp tables** — the first session already disconnected and
  dropped them. Stack all `-f`/`-c` flags in ONE psql command so apply + verify
  share a session.
- **Count/verify temp objects** with `pg_class WHERE relpersistence='t'`
  (`relkind='r'` = table, `'i'` = index). PKs/UNIQUEs auto-create indexes, so the
  index count exceeds the explicit `CREATE INDEX` count.
- **Temp tables only need the default `TEMP` privilege** (granted to PUBLIC), so
  this works even when the role has no CREATE on any schema and no `createdb`.
- **Why not `BEGIN; ... ROLLBACK;`?** That validates DML/DML-guard syntax against
  a live schema, but DDL still requires CREATE privilege on a real schema. The
  TEMP-table rewrite needs no schema rights at all.
- **Verify the rewrite didn't hit comment text.** The `sed` also rewrites
  `CREATE TABLE IF NOT EXISTS` mentions inside `--` header comments — harmless
  (comments are ignored), but be aware the file being applied is transformed, so
  diff against the real `schema.sql` before applying for real.
- **Multi-tenant DDL convention used in the drafted schema** (worth reusing):
  one shared schema + `site_id` FK `ON DELETE CASCADE` on every content row;
  `text` + `CHECK` instead of ENUM types (extend via DROP/ADD CONSTRAINT, not type
  surgery); `id bigint GENERATED ALWAYS AS IDENTITY`; idempotent
  `CREATE TABLE IF NOT EXISTS`; no triggers/functions.
