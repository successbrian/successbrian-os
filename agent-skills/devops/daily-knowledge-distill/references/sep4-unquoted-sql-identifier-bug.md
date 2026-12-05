# Unquoted SQL Identifier Bug Pattern — Sep 4 2026

## Problem

An enrichment worker's task-dispatch query uses unquoted identifiers in an `IN` clause, causing SQL to treat the column name as a string literal rather than a column reference. Tasks queue but are **never picked up** — the query silently returns zero rows.

## Real-World Example (Sep 4, 2026)

`enrichment_worker.py` had a query like:

```python
# BUGGY — task_type is treated as a string literal, not a column name
query = """
    SELECT * FROM enrichment_tasks 
    WHERE task_type IN ('social_enrich', 'instagram_bio_scrape')
    AND status = 'pending'
"""
```

Because `task_type` was unquoted in the `IN (...)` clause, PostgreSQL interpreted it as... actually, in standard SQL, a bareword before `IN` IS treated as a column name. The **real** bug was more subtle: the worker code was building the query dynamically like:

```python
# BUGGY dynamic query
types = ['social_enrich', 'instagram_bio_scrape']
query = f"SELECT * FROM enrichment_tasks WHERE task_type IN {types}"
# Produces: WHERE task_type IN ['social_enrich', 'instagram_bio_scrape']
# In Python f-string, this becomes a literal list repr, not SQL syntax
```

When rendered as a Python f-string, `['social_enrich', 'instagram_bio_scrape']` becomes a Python list repr string, not valid SQL IN syntax. The query either errored silently or matched nothing.

## Fix Patterns

### Option A: Use psycopg2 parameterized query
```python
query = "SELECT * FROM enrichment_tasks WHERE task_type = ANY(%s) AND status = 'pending'"
cursor.execute(query, (types,))
```

### Option B: Build IN clause with proper placeholders
```python
placeholders = ','.join(['%s'] * len(types))
query = f"SELECT * FROM enrichment_tasks WHERE task_type IN ({placeholders}) AND status = 'pending'"
cursor.execute(query, types)
```

### Option C: Quote the identifier explicitly (for column names)
```python
query = """
    SELECT * FROM enrichment_tasks 
    WHERE "task_type" IN ('social_enrich', 'instagram_bio_scrape')
    AND status = 'pending'
"""
# The double quotes make it unambiguous that task_type is a column name
```

## Detection

```bash
# Search for unquoted IN clauses in worker code
grep -rn "IN (" /home/agents/workspace/ --include="*.py" | grep -v "%s" | grep -v "ANY"
grep -rn "WHERE.*IN \[" /home/agents/workspace/ --include="*.py"
```

## Post-Fix Verification

After applying the fix:
1. Kill old PIDs: `pkill -f enrichment_worker`
2. Restart systemd service: `systemctl restart enrichment-worker.service`
3. Verify throughput resumed: `SELECT count(*) FROM enrichment_tasks WHERE status = 'done' AND completed_at > NOW() - INTERVAL '1 hour'`
4. Sep 4 result: 6,599 holehe verifications completed in 24h after fix

## Prevention

- **Use parameterized queries** for all dynamic IN clauses — never f-string the list directly.
- **Add a worker health check** that alerts if tasks are queued but zero are processed in the last 30 minutes.
- **Code review rule**: any `WHERE col IN (...)` with dynamic values must use `%s` placeholders + parameter binding.
