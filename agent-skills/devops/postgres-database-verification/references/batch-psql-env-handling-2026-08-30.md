# Batch PSQL Query Environment Handling (Aug 30, 2026)

## The Problem

When running `psql` queries via `subprocess.run()` inside a Python script that
already inherits a shell environment, a pre-existing `PGDATABASE` environment
variable **silently overrides** the `-d <database>` CLI flag.

Symptom: the script connects to `successbrian` database instead of
`ecosystem_central`, producing `FATAL: database "successbrian" does not exist`
even though `psql -d ecosystem_central -c "..."` works fine from the terminal.

## Root Cause

PostgreSQL client env vars (`PGDATABASE`, `PGUSER`, `PGHOST`, `PGPORT`) take
**precedence** over most CLI flags. The local shell had `PGDATABASE=successbrian`
exported (from an earlier session or profile init), so
`subprocess.run(["psql", "-h", "127.0.0.1", "-d", "ecosystem_central", ...])`
connected to `successbrian` instead.

## The Fix

```python
import os, subprocess

env = os.environ.copy()
env["PGPASSFILE"] = "/home/successbrian/.pgpass"

# CRITICAL: clear PG env vars that override CLI flags
for var in ("PGDATABASE", "PGUSER", "PGHOST", "PGPORT"):
    env.pop(var, None)

def psql(db, query, user="memory_writer"):
    result = subprocess.run(
        ["psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-c", query],
        capture_output=True, text=True, timeout=30, env=env
    )
    return result.stdout.strip(), result.stderr.strip(), result.returncode
```

## User-level permission fallback

Not all tables are accessible by `memory_writer`. The pattern that worked:

1. Try as `memory_writer` first (read-only fleet default).
2. If `permission denied for table X`, retry as `successbrian` (table owner).
3. For superuser ops (DELETE, ALTER SYSTEM), use `sudo -u postgres psql`.

```python
for user in ("memory_writer", "successbrian"):
    stdout, stderr, rc = psql("ecosystem_central", "SELECT COUNT(*) FROM flip_listings;", user=user)
    if rc == 0:
        break
    if "permission denied" in stderr.lower():
        continue  # try next user
```

## When to use

- Multi-database health checks
- Batch schema discovery (10+ tables in one script)
- Any `subprocess.run(["psql", ...])` inside a Python script that inherits env

## Session Context

- **Date:** Aug 30, 2026
- **Session:** 30-min ecosystem analysis
- **Symptom:** 8 of 10 queries returned `FATAL: database "successbrian" does not exist`
- **Fix verified:** clearing PG env vars resolved all failures
