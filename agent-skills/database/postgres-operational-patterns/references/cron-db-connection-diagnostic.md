# Cron-Context DB Connection Diagnostic (Sep 16 2026)

**Trigger:** `psql` or Python scripts fail to connect from cron with no obvious reason.

## Problem
Cron jobs run with `PGPORT=6432` (stale env var from systemd service files like `msv-scraper@.service`). PostgreSQL cluster listens on port 5432. Connections fail with confusing errors.

## Diagnostic Flow (follow in order)

### 1. Check what port the env is forcing
```bash
echo "PGPORT=$PGPORT"
echo "PGUSER=$PGUSER"
```
If PGPORT is NOT 5432, that's your problem.

### 2. Find the real PostgreSQL port
```bash
pg_lsclusters
ls -la /var/run/postgresql/.s.PGSQL.*
```
Confirms actual cluster port (5432) and socket location.

### 3. Check what's listening on the wrong port
```bash
ss -tlnp | grep -E '5432|6432'
```
May show pgBouncer on 6432 vs PostgreSQL on 5432.

### 4. Connect with explicit port override
```bash
# psql — specify host AND port explicitly
PGPORT=5432 psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central -c "SELECT 1;"

# psycopg2 — pass port=5432 in connect call (overrides PGPORT env)
python3 -c "import psycopg2; conn=psycopg2.connect(host='/var/run/postgresql', port=5432, database='ecosystem_central', user='successbrian'); print('OK'); conn.close()"
```

### 5. If trust auth failure (connecting via pgBouncer on 6432)
```bash
# Error: FATAL: "trust" authentication failed
# pgBouncer userlist.txt doesn't include successbrian or postgres
cat /etc/pgbouncer/userlist.txt
# Fix: connect directly to PostgreSQL on 5432 instead of pgBouncer
```

### 6. Fix permanently (for cron jobs)
Add to cron environment or script top:
```bash
unset PGPORT  # or: export PGPORT=5432
export PGUSER=successbrian  # not postgres
```

## Error -> Fix Quick Reference

| Error | Cause | Fix |
|-------|-------|-----|
| `socket "/var/run/postgresql/.s.PGSQL.6432" failed` | PGPORT=6432 wrong | `PGPORT=5432` or `-p 5432` |
| `FATAL: "trust" authentication failed` | pgBouncer on 6432 rejecting user | Skip pgBouncer, use port 5432 directly |
| `password authentication failed` | Wrong PGUSER (postgres vs successbrian) | `PGUSER=successbrian` |
| `connection to server on socket ... failed` | No socket at that path | Check `pg_lsclusters`, use correct port |

## Key Insight
**Always specify BOTH host and port explicitly in automated contexts.** Don't rely on env vars — they're set by systemd service files and persist across sessions.
