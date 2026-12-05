# PGPORT → pgBouncer Trust Auth Failure (Sep 16 2026)

## Problem
`grade_infra_local.py` failed with:
```
psycopg2.OperationalError: connection to server at "127.0.0.1", port 6432 failed: FATAL: "trust" authentication failed
```

## Root Cause
- `PGPORT=6432` was set in the environment (legacy from PgBouncer days)
- pgBouncer is STILL running on port 6432 (not removed — contrary to prior documentation that said it was "historical")
- pgBouncer uses `auth_type = trust` with `/etc/pgbouncer/userlist.txt`
- The `postgres` user is NOT in pgBouncer's userlist → trust auth rejected
- Direct connection to 5432 with trust auth works fine

## Diagnosis Commands
```bash
# Check PGPORT
echo $PGPORT
# → 6432

# Check what's on 6432
ps aux | grep pgbouncer
ss -tlnp | grep 6432

# Check pgBouncer config
cat /etc/pgbouncer/pgbouncer.ini
cat /etc/pgbouncer/userlist.txt

# Verify direct 5432 works
psql -h 127.0.0.1 -p 5432 -U postgres -d ecosystem_central -c "SELECT 1;"
# → works (trust auth on TCP)

# Verify 6432 fails
psql -h 127.0.0.1 -p 6432 -U postgres -d ecosystem_central -c "SELECT 1;"
# → FATAL: trust authentication failed
```

## Fix Applied
Added explicit `port=5432` to `DB_CONFIG` dict in `grade_infra_local.py`:
```python
# BEFORE (fails — PGPORT=6432 routes through pgBouncer)
DB_CONFIG = {'host': '127.0.0.1', 'user': 'postgres', 'database': 'ecosystem_central'}

# AFTER (works — explicit port overrides PGPORT env var)
DB_CONFIG = {'host': '127.0.0.1', 'port': 5432, 'user': 'postgres', 'database': 'ecosystem_central'}
```

Ran grader successfully: 8 items graded (5 Insane + 3 Steal tier finds).

## Why This Differs from Socket Not Found
- **Socket not found**: PGPORT points to non-existent socket path → `No such file or directory` → PgBouncer is gone
- **Trust auth failure**: PGPORT points to active pgBouncer → `FATAL: "trust" authentication failed` → PgBouncer is still running

## Lesson
When pgBouncer is still active on 6432, setting `os.environ['PGPORT']='5432'` alone may not help if a parent process re-sets it. Explicit `port=5432` in `DB_CONFIG` dict is the most robust fix — psycopg2 connection parameters always override inherited env vars. Verify pgBouncer status before diagnosing PGPORT failures: `ps aux | grep pgbouncer`.
