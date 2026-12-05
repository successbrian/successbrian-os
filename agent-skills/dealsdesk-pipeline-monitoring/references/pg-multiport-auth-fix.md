# Postgres Multi-Port Auth Fix

## Problem
Cron scripts that set `PGPORT=6432` but don't explicitly set `PGUSER` and `PGPASSWORD` fail with:
```
psycopg2.OperationalError: connection to server at "localhost" (127.0.0.1), port 6432 failed: FATAL:  "trust" authentication failed
```

## Root Cause
- Environment has `PGPORT=6432` (alt port)
- `.pgpass` only covers port 5432 entries
- `psycopg2.connect()` defaults `PGUSER` to `'postgres'` when unset
- `pg_hba.conf` requires scram-sha-256 for `postgres` user from localhost — no trust entry, no .pgpass entry, no password provided → auth fails

## Fix
Set in cron environment or script:
```bash
export PGUSER=memory_writer
export PGPASSWORD='Mem0ry_Wr1t3!2026'
```
Or in Python `get_conn()`:
```python
psycopg2.connect(
    host='127.0.0.1', port='6432',
    database='ecosystem_central',
    user='memory_writer',
    password='Mem0ry_Wr1t3!2026'
)
```

## Verification
```bash
PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -p 6432 -U memory_writer -d ecosystem_central -c 'SELECT 1'
```

## Discovered
2026-09-15 during pipeline health check. Affects velocity_aggregator.py and any script using PGPORT env var without explicit credentials.
