# BC Scout subprocess env fix (Sep 18 2026)

When running `psql` via Python `subprocess.run()` in cron/background contexts, the inherited environment may have `PGPORT=6432` (set by systemd services like `msv-scraper@.service`, `hermes-gateway-oliabo-followup.service`) even when the shell shows `PGPORT=5432`.

## Symptom
```
connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory
```

## Fix — explicit env dict in subprocess.run
```python
import os
subprocess.run(
    ['psql', '-h', '/var/run/postgresql', '-p', '5432',
     '-U', 'successbrian', '-d', 'people_unified', '-c', sql],
    env={'PGHOST': '/var/run/postgresql', 'PGPORT': '5432',
         'PGUSER': 'successbrian', 'PATH': os.environ['PATH']}
)
```

## Verified: psql -f is more reliable than psycopg2 for bulk cron inserts
The Business Credit Scout Sep 18 session confirmed that `psql -f /tmp/file.sql` for multi-statement SQL files (DO blocks, batch inserts) is more reliable than running the same logic via Python subprocess.run. Write SQL via `write_file`, execute via `terminal('psql -h /var/run/postgresql -U successbrian -d people_unified -f /tmp/file.sql')`.

## Diagnostic flow for cron DB connection failures
1. Check `echo $PGPORT` — if 6432, that's the stale value
2. Check `ls /var/run/postgresql/.s.PGSQL.*` — find actual port (5432)
3. Override: pass `-p 5432` explicitly or set env PGPORT=5432
4. Verify: `PGPORT=5432 psql -h /var/run/postgresql -U successbrian -d target_db -c "SELECT 1"`
5. Make permanent: add PGPORT override to script startup, not per-call

See `references/cron-db-connection-diagnostic.md` for full procedure.
