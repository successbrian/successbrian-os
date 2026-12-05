# Statement Timeout Fix for PostgreSQL Queries

## Issue
In the enrichment-service-monitor script (and other scripts querying the PostgreSQL database), queries would hang indefinitely due to LWLock contention on the `people.tasks` and `people.people` tables. The script had a `connect_timeout=5` but no `statement_timeout`, so after connecting, a query could block forever.

## Fix
Add `options="-c statement_timeout=5000"` to the `psycopg2.connect()` call to set a statement timeout of 5 seconds.

Example:
```python
conn = psycopg2.connect(
    host="127.0.0.1",
    port=5432,
    dbname="people_unified",
    user="successbrian",
    connect_timeout=5,
    options="-c statement_timeout=5000"
)
```

## Why
This prevents the script from hanging when the database is under heavy load or experiencing lock contention, allowing the monitoring script to complete its check and move on.

## Related
- Enrichment service monitor skill: enrichment-service-monitor
- PostgreSQL connection exhaustion skill: postgres-connection-exhaustion