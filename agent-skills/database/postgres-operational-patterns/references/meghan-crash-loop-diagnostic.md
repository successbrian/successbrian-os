# Meghan-Processor Crash Loop Diagnostic (Sep 18 2026)

## Observed Behavior
- `meghan-processor.service` restart counter reached **862** within hours
- Crash error: `psycopg2.OperationalError: connection to server at "127.0.0.1", port 6432 failed: FATAL: "trust" authentication failed`
- Systemd auto-restarts every ~10s (RestartSec=10 in service file)
- Process appears "healthy" after restart (Redis OK, A2A registered, cycles running) but re-crashes on reconnect

## Root Cause
The `meghan_processor.py` script defaults `PG_HOST = os.getenv('PG_HOST', 'localhost')` with no explicit port. In systemd/cron contexts, `PGPORT=6432` is inherited from the environment, routing psycopg2 through pgBouncer (still listening on 6432). pgBouncer's `userlist.txt` does not include the `postgres` user → trust auth rejected → crash.

## Why It Auto-Recovers but Never Fixes
The crash happens during DB connection at startup. Systemd restarts it (Restart=always). After restart, it gets a fresh process that briefly connects (possibly via a different code path or timing window), works for a few cycles, then crashes again on reconnect when PGPORT is re-inherited.

## Fix (confirmed working)
Explicit `port=5432` in the psycopg2 connect call:
```python
conn = psycopg2.connect(host='127.0.0.1', port=5432, user='gamma_fleet', password='gamma_access_2026', dbname='leads_db')
```
Or set `os.environ['PGPORT'] = '5432'` BEFORE importing psycopg2.

## Diagnostic Recipe for Any Service Crash Loop
1. Check restart counter: `systemctl show <service> -p NRestarts`
2. Check first crash log: `journalctl -u <service> --no-pager | grep -i "OperationalError\|Error\|Failed" | head -5`
3. Check current PGPORT: `cat /proc/<PID>/environ 2>/dev/null | tr '\0' '\n' | grep PGPORT`
4. Check what's listening on the error port: `ss -tlnp | grep <port>`
5. Verify direct connection: `psql -h 127.0.0.1 -p 5432 -U <user> -d <db> -c "SELECT 1"`
6. Check pgBouncer: `ps aux | grep pgbouncer; cat /etc/pgbouncer/userlist.txt`
7. Fix: explicit port in connection string or env var override before import
