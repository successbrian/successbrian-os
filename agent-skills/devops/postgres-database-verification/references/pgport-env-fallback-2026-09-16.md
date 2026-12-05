# PGPORT Env Var Socket Fallback Failure (Sep 16 2026)

## Problem
PGPORT=6432 is inherited from systemd PID 1 on this machine. When scripts call psql without explicit -h/-p flags (or psycopg2.connect without host/port), psql attempts a Unix socket connection at /var/run/postgresql/.s.PGSQL.6432 — which does not exist.

## Symptom
psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory

## Root Cause
- PostgreSQL 16 cluster runs on 127.0.0.1:5432 (verified via pg_lsclusters)
- Port 6432 has NO PostgreSQL — it's occupied by a Python service (likely PgBouncer or proxy)
- PGPORT=6432 is set at the system level (inherited by all processes from PID 1)
- psql, when PGHOST is empty and PGPORT is set, constructs socket path /var/run/postgresql/.s.PGSQL.<PGPORT>
- No cluster listens on that socket → failure

## Fix
Always specify TCP connection parameters explicitly in scripts:

psql subprocess calls:
  WRONG: subprocess.run(["psql", "-U", "successbrian", "-d", DB, "-t", "-A", "-c", sql])
  CORRECT: subprocess.run(["psql", "-h", "127.0.0.1", "-p", "5432", "-U", "successbrian", "-d", DB, "-t", "-A", "-c", sql])

psycopg2:
  WRONG: psycopg2.connect(host="/var/run/postgresql", dbname=DB, user="successbrian")
  CORRECT: psycopg2.connect(host="127.0.0.1", port=5432, dbname=DB, user="successbrian")

## Scope
~50 scripts in /home/successbrian/scripts/ use bare psql -U without -h/-p. Many are fine (they target people_unified with -h localhost or use memory_writer user). The critical ones target ecosystem_central and lack explicit host/port — these fail.

## Verification Pattern
Test both with and without -h to confirm the fix matters:
  psql -U successbrian -d ecosystem_central -t -A -c "SELECT 1;"  → should FAIL (socket error)
  psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central -t -A -c "SELECT 1;"  → should PASS (returns 1)

## Scripts Fixed (Sep 16 2026)
- ecosystem_integration.py — psql() function
- serendipity_capture.py — both psql() functions (lines 23, 112)
- serendipity_extractor.py — psql() function
- serendipity_daily_brief.py — psql() function
- mini_deep_dig_runner.py — psycopg2.connect() in get_conn()

## Related
- batch-psql-env-handling-2026-08-30.md — covers PGDATABASE env var silently overriding -d (same class of env-var espionage issue)
- Peer-Auth Socket Failure from Cron/Network — a DIFFERENT issue (peer auth, not PGPORT) documented in SKILL.md