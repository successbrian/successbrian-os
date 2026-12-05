# Production Tracker — people_unified Connection Gap (Sep 1 2026, 14:00–14:45 CDT)

## Run context
Hourly production tracker collection cron. Pre-run script reported 6 critical alerts including `oliabo_leads.leads_produced_hour: 0.0`. Verified via direct DB queries that oliabo leads were actually flowing (2,252/hr in eco_central, 2,021/hr in people_unified). The 0-values were stale pre-run data, but investigation revealed a deeper connection gap in `production_tracker.py`.

## Root cause: people_unified connection never succeeds

`production_tracker.py` hardcodes:
```python
PEOPLE_DB_HOST = os.environ.get("PEOPLE_DB_HOST", "your-value-here")
```

But `people_unified` is actually on **`100.118.53.47`** (Tailscale), not localhost. The `.pgpass` entry for that host uses user **`successbrian`** (not `postgres`), so even when the script is run with correct env vars, the default credentials fail.

Result: `get_people_conn()` raises `password authentication failed`, which is silently caught in `collect_all_metrics()`'s `finally` block. The `conn_people` parameter is always `None`, so `collect_oliabo_leads()` skips the people_unified source entirely.

## Evidence

### Wrong host + wrong user
```bash
# This fails (default user postgres, wrong host for people_unified)
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U postgres -d people_unified
# FATAL: password authentication failed for user "postgres"

# This works (correct user from .pgpass)
PGPASSFILE=~/.pgpass psql -h 100.118.53.47 -U successbrian -d people_unified -c "SELECT 1;"
# ✓
```

### Cross-database queries don't work
```sql
-- From ecosystem_central, this fails:
SELECT count(*) FROM people_unified.people.people WHERE ...;
-- ERROR: cross-database references are not implemented
```

### people_unified queries hang under load
```bash
# Even with correct credentials, this hangs beyond 720s:
PGPASSFILE=~/.pgpass psql -h 100.118.53.47 -U successbrian -d people_unified -c \
  "SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';"
# [Command timed out after 720s]
```

### Actual people_unified lead flow (verified with short timeout)
```bash
timeout 30 psql -h 127.0.0.1 -U postgres -d people_unified -c \
  "SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';"
# count: 2020  (at 14:45 CDT)
```

## Impact on metrics

| Metric | eco_central only | people_unified included (actual) |
|---|---|---|
| leads_produced_hour | 2,252 | +2,020 = 4,272 |
| leads_with_email_hour | 2,251 | unknown (query hangs) |

The tracker's oliabo lead metrics are **correct by accident** for `lead_scraper.oliabo_leads` (which is the legacy but still-active feed in eco_central). The people_unified feed is silently dropped, so the metric undercounts total production but doesn't false-zero.

## Verification protocol for this gap

```bash
# 1. Confirm people_unified is NOT on localhost
grep "people_unified" ~/.pgpass
# Expected: 100.118.53.47:5432:people_unified:successbrian:...

# 2. Confirm production_tracker.py people DB host
grep "PEOPLE_DB_HOST" ~/.hermes/scripts/production_tracker.py
# Expected: 127.0.0.1  <-- WRONG

# 3. Test direct connection with correct user
PGPASSFILE=~/.pgpass psql -h 100.118.53.47 -U successbrian -d people_unified -c "SELECT count(*) FROM people.people LIMIT 1;"

# 4. Test if people_unified queries hang
timeout 30 psql -h 100.118.53.47 -U successbrian -d people_unified -c \
  "SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';"
```

## Fix direction (not applied in this session)

The production_tracker.py needs either:
1. **Environment override:** Set `PEOPLE_DB_HOST=100.118.53.47` and `PEOPLE_DB_USER=successbrian` via the cron job's env
2. **Separate collector:** Move people_unified metric collection to a separate script/process that connects directly, avoiding cross-DB dependency
3. **Timeout guard:** Add `statement_timeout = '15s'` to the people_unified connection so hangs don't stall the entire collection run

Option 1 is the smallest change. Option 3 is mandatory regardless — the current script can hang indefinitely on people_unified queries.
