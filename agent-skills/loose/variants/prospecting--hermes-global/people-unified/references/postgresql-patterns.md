# PostgreSQL Patterns & Pitfalls

## Cross-Database Queries

PostgreSQL does NOT support cross-database queries. You cannot do:

```sql
SELECT * FROM db1.schema.table JOIN db2.schema.table ON ...  -- ERROR
```

**Workaround:** Use Python with `psycopg2` to connect to both databases and transfer data
programmatically, or use `dblink`/`postgres_fdw` extensions (requires setup).

## COPY vs \\\\copy

- `\\\\copy` is a **psql meta-command** — runs on the client side, reads/writes local files
- `COPY` (without backslash) is **SQL** — runs on the server side, requires superuser or specific permissions

**CRITICAL:** `\\\\copy` CANNOT be used inside a multi-statement `psql -c "..."` string. The
backslash is treated as a literal character. This fails:

```bash
psql -d db -c "
    CREATE TEMP TABLE t (x TEXT);
    \\\\copy t FROM '/tmp/file.csv' WITH CSV HEADER;  # ← SYNTAX ERROR
    INSERT INTO real_table SELECT * FROM t;
"
```

**Fix:** Split into separate `psql` calls or use `COPY ... FROM STDIN` in a Python script.

## Temp Tables Are Session-Scoped

A temp table created in one `psql -c` call does NOT exist in the next call:

```bash
psql -d db -c "CREATE TEMP TABLE t (x TEXT);"       # Session A
psql -d db -c "INSERT INTO t VALUES ('test');"       # Session B — ERROR: t does not exist
```

**Fix:** Do ALL operations on the temp table within a single `psql -c` call, or use a
Python script that holds a single connection across all operations.

## Bulk Data Import (FEC Pattern)

Loading millions of records from a CSV into a PostgreSQL table:

```python
import subprocess

# 1. Create the CSV with the exact columns matching the target table
# 2. Use \\\\copy in a single psql call (temp table + copy + insert)

sql = f\"\"\"
CREATE TEMP TABLE raw (col1 TEXT, col2 TEXT);
\\\\copy raw FROM '/tmp/data.csv' WITH (FORMAT csv, HEADER true);
INSERT INTO real_table (col1, col2) SELECT col1, col2 FROM raw;
\"\"\"

# Single call — temp table and copy in same session
subprocess.run(['psql', '-d', 'db', '-c', sql], timeout=600)
```

For VERY large files (millions of rows), split the CSV into chunks and process
each in a separate subprocess call.

**Alternative: Direct COPY with matching columns**

When the CSV columns match the target table exactly, skip the temp table entirely:

```bash
psql -d db -c "\\\\copy people.people (first_name,last_name,city,state,occupation,extra_data) FROM '/tmp/data.csv' WITH (FORMAT csv, HEADER true);"
```

This is the fastest approach — no temp table, no INSERT-SELECT. Works in a standalone `psql -c` call because `\\\\copy` is the only statement.

## JSONB Construction

```sql
-- Build JSONB from individual fields (preferred)
jsonb_build_object('amount', amount_col, 'year', year_col)

-- Or cast a JSON string
'{"amount": "250"}'::jsonb
```

When inserting via string interpolation, escape single quotes in the JSON string:
```python
extra = json.dumps({"amount": amount})
e_extra = extra.replace("'", "''")
sql = f"INSERT INTO t (extra_data) VALUES ('{e_extra}'::jsonb)"
```

## UUID vs Text Joins

When joining tables on UUID columns, use the UUID type directly — NOT a text cast:

```sql
-- GOOD (uses index)
ON e.person_id = l.person_uuid

-- BAD (ignores index, slow)
ON e.person_id::text = l.person_uuid::text
```

## ON CONFLICT DO NOTHING

Silently skips rows that violate a unique constraint. Useful for idempotent inserts
but can hide errors — check rowcount to verify data was inserted:

```sql
INSERT INTO t (col) VALUES ('x') ON CONFLICT DO NOTHING;
-- If INSERT 0 0, the row already existed
```

## TIMESTAMP vs TIMESTAMPTZ

- `TIMESTAMP` — no timezone, stored as-is
- `TIMESTAMPTZ` — timezone-aware, converted to UTC on insert

Our schema uses `TIMESTAMP` (no timezone). All timestamps are assumed to be
America/Chicago (CDT). Don't mix timezones.

## Permission Denied for Table Owned by postgres

If `psql -U successbrian` gives "permission denied for table people" even though
the user owns the schema, the table is owned by `postgres` (not `successbrian`).

Check: `\dt people.people` shows `postgres` in the owner column.

Fix:
```bash
sudo -u postgres psql -d people_unified -c "
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA people TO successbrian;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA people TO successbrian;
"
```

This happens when tables were created via `sudo -u postgres psql` commands. The
fix is idempotent — safe to run again. Do NOT change table ownership to
`successbrian` (breaks other processes expecting `postgres` ownership).
