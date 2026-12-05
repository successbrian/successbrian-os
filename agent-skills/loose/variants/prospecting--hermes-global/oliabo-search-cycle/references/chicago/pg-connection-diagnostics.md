# PG Connection Diagnostics — Chicago Scout Cycle

## Symptom: All Pipeline SQL Returns "err"

When the cycle script output shows:
```
Pipeline: err | Scraper: err | Sent: err
```

The `run_pipeline_sql()` function now prints the actual PG error. Look for:
```
⚠️  pipeline_count: PG ERROR — ...
```

### Common Root Causes

**1. Stale `.pgpass` password (most common)**
The `memory_writer` user's PostgreSQL password may drift from what's stored in
`/home/successbrian/.pgpass`. The `.pgpass` file is correct, but the actual
database password was changed (e.g., by another agent or automated process).

*Diagnostic command:*
```bash
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer \
  -d people_unified -tA -c "SELECT 1;"
```
Expected: `1`. If this fails with:
- `password authentication failed for user "memory_writer"` → password drift
- `fe_sendauth: no password supplied` → PGPASSFILE not set or permissions wrong

*Fix:*
```bash
sudo -u postgres psql -c "ALTER USER memory_writer WITH PASSWORD 'Mem0ry_Wr1t3!2026';"
```

**2. `.pgpass` file permissions**
The file must be mode 0600 (`-rw-------`). If changed:
```bash
chmod 600 /home/successbrian/.pgpass
```

**3. PostgreSQL not running**
```bash
sudo systemctl status postgresql
# or
pg_isready -h 127.0.0.1 -p 5432
```

**4. Query timeout**
The enrichment query has a 60-second timeout and can be slow on large
datasets. If the error says "timeout", the data volume may have grown
beyond the existing query plan. Consider adding an index on
`people.pipelines(pipeline, person_id)`.

## Architecture Note

The `pg()` function in the cycle script captures stderr from `psql` and returns
it as `{"rows": [], "error": "<stderr>"}`. The refactored `run_pipeline_sql()`
uses a `_query()` helper that prints errors inline AND collects them in
`results["_pg_errors"]` for the structured report. Both the cron output and
the orchestrator report now carry the full error message.
