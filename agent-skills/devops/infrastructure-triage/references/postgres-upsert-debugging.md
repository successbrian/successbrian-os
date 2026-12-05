# PostgreSQL Upsert Debugging Patterns

## Pattern 1: "not all arguments converted during string formatting"

**Symptom:** PostgreSQL (psycopg2) raises `TypeError: not all arguments converted during string formatting`.

**Root cause:** Mismatch between `%s` placeholders in the SQL and the number of values in the params tuple.

**How to diagnose:**
```python
# Count placeholders in the SQL
sql = """INSERT INTO table (col1, col2, col3) VALUES (%s, %s, %s)"""
placeholder_count = sql.count('%s')

# Count params (CAREFUL: multi-line tuples with nested commas)
# DON'T use simple comma-split — it breaks on find.get("url", "")
# Instead, count the actual Python expressions in the tuple
params = ("val1", var2, func("a", "b"), var3)
param_count = len(params)

# Mismatch → fix one or the other
```

**Real case (Aug 2026):** `dealsdesk_agent.py` had 12 params but 11 `%s` placeholders. An orphan `f"p{priority}"` was left over from a removed column. Removing it fixed the error instantly.

**Pitfall:** The error message "not all arguments converted during string formatting" is a Python `%` operator error, not a PostgreSQL error. psycopg2 uses `%s`-style placeholders internally. Too many params → this error. Too few params → "not enough arguments for format string."

## Pattern 2: "no unique or exclusion constraint matching the ON CONFLICT specification"

**Symptom:** `ON CONFLICT (col1, col2) DO UPDATE SET ...` fails even though a matching unique index exists.

**Root cause:** The unique index is **partial** — it has a `WHERE` clause. PostgreSQL requires the ON CONFLICT clause to include the same predicate.

**Example — broken:**
```sql
-- Index: CREATE UNIQUE INDEX idx_source_url ON marketplace_listings (source, url)
--        WHERE url IS NOT NULL AND url <> '';

-- This FAILS because the index is partial:
INSERT INTO marketplace_listings (...) VALUES (...)
ON CONFLICT (source, url) DO UPDATE SET ...;
```

**Fix — add the index predicate:**
```sql
INSERT INTO marketplace_listings (...) VALUES (...)
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...;
```

**How to diagnose:**
```sql
-- Check if the index is partial
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'your_table'
  AND indexdef ILIKE '%unique%';
-- Look for WHERE clause in indexdef — that's a partial index.
```

**Real case (Aug 2026):** `marketplace_listings` in `ecosystem_central` has a partial unique index on `(source, url) WHERE url IS NOT NULL AND url <> ''`. The INSERT used `ON CONFLICT (source, url)` without the WHERE predicate. PostgreSQL 16 rejected it. Adding `WHERE url IS NOT NULL AND url <> ''` fixed it.
