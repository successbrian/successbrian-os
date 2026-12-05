# DB Password Drift — Jul 13, 2026

## Symptom
The cycle script ran successfully but ALL pipeline queries returned zero/none:
```
Pipeline: 0 leads        ← suspicious, should be ~420K
Email: 0/0 (None%)
```

The A2A hub ops (heartbeat, poll, ack, message/send) worked fine — only database queries failed.

## Root Cause
The PostgreSQL server-side password for `memory_writer` user was out of sync with `~/.pgpass`.

- `.pgpass` contained: `Mem0ry_Wr1t3!2026`
- Server expected: something else (password had been changed independently)

All psql calls via `PGPASSFILE=/home/successbrian/.pgpass` failed with:
```
FATAL: password authentication failed for user "memory_writer"
password retrieved from file "/home/successbrian/.pgpass"
```

## Detection

```bash
# Direct test — same connection method the cycle script uses
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 \
  -U memory_writer -d people_unified -tA -c "SELECT 1;"
# Returns "FATAL: password authentication failed" if synced
# Returns "1" if working
```

Compare against sudo-based direct connection:
```bash
sudo -u postgres psql -c "SELECT 1;"
# Works because peer auth as postgres superuser
```

## Fix

Resync the server-side password to match `.pgpass`:

```bash
sudo -u postgres psql -c "ALTER USER memory_writer WITH PASSWORD 'Mem0ry_Wr1t3!2026';"
```

Then verify:
```bash
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 \
  -U memory_writer -d people_unified -tA -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"
# Should return ~420,034
```

## Prevention / Monitoring

**For the cycle script:** The `audit_pipeline()` function should distinguish between "empty pipeline" and "connection failure." A suggested pattern:

```python
# After first query, check for connection error
r = pg_query("people_unified", "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';")
if r.get("error") and "password authentication" in r["error"]:
    report["db_alert"] = "password_auth_failed"
    _log("  ⚠️ DB ALERT: password authentication failed — pipeline zero is a false negative")
    return results
```

Currently the cycle script treats `pt = None` and `pt = 0` identically — both produce `Pipeline: 0 leads` in the log. Adding this check would let the orchestrator distinguish a real empty pipeline from a broken DB connection.

## First Occurrence
- **Date:** 2026-07-13
- **Cycle:** ~07:34 UTC
- **Context:** First cycle after the hub had been stable for 11.7h; password had drifted sometime between Jul 11 and Jul 13
- **Resolution:** ALTER USER + re-run cycle
