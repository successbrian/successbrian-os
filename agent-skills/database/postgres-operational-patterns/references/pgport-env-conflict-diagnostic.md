# PGPORT Environment Conflict — Diagnostic Session (Sep 16 2026)

## Problem
`serendipity_daily_comparison.py` failed with:
```
psycopg2.OperationalError: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory
	Is the server running locally and accepting connections on that socket?
```

## Root Cause
- `PGPORT=6432` was set in the cron/systemd environment (from systemd service files: `msv-scraper@.service`, `hermes-gateway-oliabo-followup.service`)
- The actual PostgreSQL cluster listens on port **5432** (confirmed by `pg_lsclusters`, socket file at `/var/run/postgresql/.s.PGSQL.5432`)
- `psycopg2.connect(host="/var/run/postgresql", ...)` did NOT specify a port → picked up `PGPORT=6432` from environment → wrong socket

## Fix Applied
Added `os.environ['PGPORT'] = '5432'` before importing psycopg2 in:
- `/home/agents/workspace/scripts/serendipity_daily_comparison.py`
- `/home/successbrian/scripts/serendipity_daily_comparison.py`

This matches the established pattern used by `kb_insert_stale_gate_20260913_1600.py` and `insert-cycle-summary-sep13.py`.

## Verification
Ran script with `PGPORT=6432` in simulated cron environment — exit 0, no socket error, correct output.

## Why PGPORT=6432 Exists
Per `references/k11-alpha-postgres-optimization-2026-09-05.md`, PgBouncer was historically on port 6432. PostgreSQL cluster is now on 5432. Systemd service files still set `PGPORT=6432` as a legacy env var. Scripts using `psycopg2.connect(host="/var/run/postgresql")` without specifying a port inherit this stale value.

## Lesson
Always explicitly set `PGPORT=5432` or pass `port=5432` when connecting to ecosystem_central from Python scripts in cron/background contexts. Do NOT rely on inherited env vars.
