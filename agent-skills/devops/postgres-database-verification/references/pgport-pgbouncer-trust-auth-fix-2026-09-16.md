# PgBouncer Trust Auth Fix (Sep 16, 2026)

## Problem
PGPORT=6432 routes through PgBouncer (not a native PostgreSQL cluster). PgBouncer has its own pg_hba rules. The postgres user has NO trust auth at pgbouncer — scripts using psycopg2.connect(host="localhost", port=6432) with default user="postgres" fail with "trust" authentication failed (misleading — not a "wrong user" error).

## Fix
Set PGUSER=successbrian (has trust auth at 6432):
```bash
PGHOST=localhost PGPORT=6432 PGUSER=successbrian PGPASSWORD='Mem0ry_Wr1t3!2026' \
  psql -d ecosystem_central -c "SELECT 1;"
```
Or for Python scripts:
```python
psycopg2.connect(host="localhost", port=6432, database="ecosystem_central", user="successbrian", password="Mem0ry_Wr1t3!2026")
```

## Affected
- velocity_aggregator.py (fixed Sep 16 01:15 CDT by setting PGUSER env var)
- ~50 scripts fleet-wide potentially affected (if they use PGPORT=6432 + postgres user)

## Verification
```bash
# Test successbrian (works):
PGHOST=localhost PGPORT=6432 PGUSER=successbrian PGPASSWORD='Mem0ry_Wr1t3!2026' psql -d ecosystem_central -c "SELECT 1;"

# Test postgres (fails with trust auth):
PGHOST=localhost PGPORT=6432 PGUSER=postgres PGPASSWORD='' psql -d ecosystem_central -c "SELECT 1;"
# ERROR: connection to server at "localhost" (127.0.0.1), port 6432 failed: FATAL:  "trust" authentication failed
```
