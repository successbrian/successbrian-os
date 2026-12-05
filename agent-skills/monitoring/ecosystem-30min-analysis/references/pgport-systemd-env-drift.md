# PGPORT Systemd Environment Drift

## Problem
Service fails to connect to Postgres with error: `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory`

Postgres is actually running on port 5432 (verified via `psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -c "SELECT 1;"`), and the socket file exists at `/var/run/postgresql/.s.PGSQL.5432`.

## Root Cause
`systemctl show-environment` returns `PGPORT=6432` — a stale value from when Postgres (or a proxy) previously ran on port 6432. Python's psycopg2 inherits `PGPORT` from the systemd environment, overriding the default port.

## Detection (Sep 18 2026 — daily-pipeline-report)
```bash
systemctl show-environment | grep PGPORT
# Returns: PGPORT=6432

# Compare with actual Postgres port:
cat /etc/postgresql/16/main/postgresql.conf | grep "^port"
# Returns: port = 5432

# Verify actual connectivity:
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -c "SELECT 1;"
```

## Fix
```bash
sudo systemctl set-environment PGPORT=5432
sudo systemctl restart <affected-service>
```

**Note**: `systemctl set-environment` requires sudo/interactive auth. Cannot be done from cron without sudo. daily-pipeline-report was failing since Sep 17 11:30 CDT before this fix.

## Affected Services (as of Sep 18 2026)
- daily-pipeline-report — was failing 20h before fix
- Any other service that inherits PGPORT and connects to Postgres via Unix socket

## Related
- Port 6432 still has a TCP listener (`ss -tlnp sport = :6432`) — may be an unrelated process. Postgres main is on 5432.
- pgbouncer on port 6432 (manual TCP instance) still operational despite systemd being masked.
