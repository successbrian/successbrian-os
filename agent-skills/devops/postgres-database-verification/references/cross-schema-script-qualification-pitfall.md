# Cross-Schema Script Qualification Pitfall

**Discovered:** Sep 15 2026 — create_tasks.py failed with `relation "sbos_goals" does not exist` because the table lives in `successbrian_os` schema, not `public`, and psycopg2 resolves unqualified names to `public`.

## The Problem

Python scripts using psycopg2 connect with a clean DSN (e.g., `host=localhost dbname=ecosystem_central user=successbrian`). When these scripts query unqualified table names like `sbos_goals`, Postgres resolves them via `search_path` — which defaults to `$user,public` for a `successbrian` connection. Since `sbos_goals` lives in `successbrian_os` schema, the query fails.

In `psql`, the `search_path` may be different (set at the database or role level), so the same query might work in psql but fail in Python.

## The Pattern

When a script queries tables in `ecosystem_central` and receives `relation "X" does not exist`:

1. **Don't just add the schema to the FROM clause.** First verify WHERE the table actually lives:
   ```sql
   SELECT table_schema FROM information_schema.tables WHERE table_name = 'X';
   ```
2. **Schema-qualify all table references in the script SQL.** Always use `schema.tablename` in psycopg2 queries.
3. **Verify column names exist.** Column names in scripts may diverge from actual table columns (e.g., `title` vs `goal_name`, `source` vs `tracking_source`, `created_by` not existing on a table). Query `information_schema.columns` before running the script.
4. **Dry-run INSERTs.** For any script that writes data, wrap in a transaction:
   ```python
   cur.execute("BEGIN; " + script_sql + " ROLLBACK;")
   ```

## Affected Tables in ecosystem_central

| Table | Actual Schema | Common Misconception |
|-------|--------------|---------------------|
| `sbos_goals` | `successbrian_os` | Assumed in `public` |
| `sbos_projects` | `successbrian_os` | Assumed in `public` |
| `sbos_tasks` | `successbrian_os` | Assumed in `public` |
| `system_operations_log` | `public` | Correct — but verify anyway |

## Verification Query Template

Before running any script that references cross-schema tables, run this to confirm schema and columns:

```python
import psycopg2
conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="ecosystem_central", user="successbrian")
cur = conn.cursor()

# Step 1: Find which schema the table lives in
cur.execute("""
    SELECT table_schema FROM information_schema.tables 
    WHERE table_name = %s
""", ('tablename',))
schemas = [r[0] for r in cur.fetchall()]
assert schemas, f"Table 'tablename' not found in any schema"
schema = schemas[0]

# Step 2: Verify columns exist
cur.execute("""
    SELECT column_name FROM information_schema.columns 
    WHERE table_schema = %s AND table_name = %s
    ORDER BY ordinal_position
""", (schema, 'tablename'))
cols = [r[0] for r in cur.fetchall()]
# Compare cols against what your script references — flag mismatches

# Step 3: Dry-run write operations
cur.execute("BEGIN; " + your_insert_sql + " ROLLBACK;")
```

## Key Lesson

psycopg2 + psycopg2.connect() with a bare DSN → search_path defaults to `public` only.  
psql + peer auth → search_path may include additional schemas.  
**The two tools can resolve the same unqualified table name differently.** Always schema-qualify in script SQL.
