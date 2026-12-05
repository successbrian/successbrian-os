# SearXNG Native Instance Downtime Detection & Grader Fallback

## Problem

`grade_infra_local.py` (`~/.hermes/profiles/dealsdesk/scripts/`) depends on the **native SearXNG** instance at `127.0.0.1:8889` for real market price lookups. When down, the script silently falls back to `mkt = float(price) * 1.4`. The grader still runs but values are less accurate.

**Key distinction:** Port **8889** (native, for infra grader) is separate from port **8888** (main agent SearXNG, documented in AGENTS.md as `http://100.118.196.66:8888`).

## Diagnosis Checklist

```bash
systemctl is-active searxng-native.service           # masked? 
ss -tlnp | grep 8889                                    # empty = not listening
ls /opt/searxng/src/searx/webapp.py                    # missing if only .pyc in __pycache__
ps aux | grep searxng | grep -v grep                   # stale root process
grep -iE 'port|bind' /opt/searxng/conf/settings_native.yml  # expect port: 8889
```

## Common Failure Modes

| Symptom | Root Cause | Fix |
|---------|-----------|-----|
| 8889 not listening, service "masked" | Disabled/masked, no auto-restart | `systemctl unmask searxng-native.service; systemctl start` (if source exists) |
| Root searxng PID alive but no socket FDs | Crashed/hung after startup | Restart instance; reinstall SearXNG native branch if webapp.py missing |
| webapp.py source missing, only `.pyc` | Source deleted, bytecode cache remained | Restore from git or `pip install searxng` native branch |
| 8888 responds but 8889 doesn't | Two separate instances | Start native instance via `start_native.sh` |

## start_native.sh

```bash
#!/bin/bash
export SEARXNG_SETTINGS_PATH=/opt/searxng/conf/settings_native.yml
export PYTHONPATH=/opt/searxng/src:$PYTHONPATH
cd /opt/searxng/src
exec /opt/searxng/venv/bin/python /opt/searxng/src/searx/webapp.py
# NOTE: webapp.py must exist; if missing, this fails silently
```

## Impact When SearXNG Is Down

1. `searxng_search()` catches exception → returns `None`
2. Fallback: `mkt = float(price) * 1.4`
3. `calculate_salvage()` still applies title-based bonuses
4. Tier uses synthetic market value (less accurate than real sold comps)
5. **No error raised or logged** — fallback is invisible to caller

## Post-Grading Verification (6-hour cron run)

```bash
# 1. Confirm grading_queue entries updated
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT status, COUNT(*) FROM grading_queue gq \
   JOIN marketplace_listings ml ON gq.listing_id = ml.id \
   WHERE ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing') \
   GROUP BY gq.status ORDER BY gq.status;"

# 2. Verify marketplace_listings fields populated
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT id, title, price, market_value, discount_pct, deal_tier \
   FROM marketplace_listings \
   WHERE market_value IS NOT NULL AND created_at::date = CURRENT_DATE \
   ORDER BY id DESC LIMIT 10;"

# 3. Confirm no pending items remain
psql -h 127.0.0.1 -U postgres -d ecosystem_central -tAc \
  "SELECT count(*) FROM grading_queue WHERE status='pending' \
   AND listing_id IN (SELECT id FROM marketplace_listings \
   WHERE scraped_via IN ('infra_sourcing','manual_infra_sourcing'));"

# 4. Log run to system_operations_log (DB-only)
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "INSERT INTO system_operations_log (subsystem, action_type, status, payload) \
   VALUES ('infra_grader', 'grade_infra_local', 'success', \
   '{\"items_graded\": N, \"items_skipped\": N, \"searxng_available\": BOOL, \"fallback_used\": BOOL}');"
```