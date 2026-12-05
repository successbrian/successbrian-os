# Query Timeout Patterns for Large Pipelines

**Observed:** Jul 14, 2026 cycle
**Symptom:** `subprocess.TimeoutExpired` on `people.emails` JOIN queries

## Problem

Large pipeline queries timeout after 15 seconds:
```python
# TIMED OUT - joins entire emails table
r = subprocess.run(['psql', '-U', role, '-d', db, '-t', '-A', '-c', long_sql],
                   capture_output=True, text=True, timeout=15)
```

## Working Pattern

Use smaller, bounded queries for reliable results:

```sql
-- FAST: Count only (uses index)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';

-- SLOW: JOIN on large emails table (times out)
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';

-- FAST ALTERNATIVE: Use LIMIT with subquery
SELECT COUNT(*) FROM (
    SELECT e.person_id FROM people.pipelines pl
    JOIN people.emails e ON e.person_id = pl.person_id
    WHERE pl.pipeline = 'oliabo_fresno'
    LIMIT 10000
) sub;

-- RELIABLE: Top N sources query (usually under 15s)
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY ppl.source ORDER BY cnt DESC LIMIT 5;
```

## Script Pattern for Timeouts

Wrap all `subprocess.run()` calls in try/except:

```python
def pg_unix(sql, timeout=15):
    try:
        r = subprocess.run(['psql', '-U', role, '-d', db, '-t', '-A', '-c', sql],
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else f"ERROR"
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return f"ERROR: {e}"
```

Always use bounded timeout values (10-15s) in cron scripts to prevent cycle hangs.