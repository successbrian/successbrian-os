# Serendipity Pipeline — Verification & State Guide

Last verified: 2026-09-16

## Database Routing

All pipeline scripts connect to `ecosystem_central` (PostgreSQL), NOT the `altair` database.

```bash
# Correct connection
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central

# WRONG — this is a different database
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair
```

Python scripts use `DB = "ecosystem_central"`.

## Quick State Check

```bash
# Captures (side-findings)
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT status, COUNT(*) FROM altair.serendipity_captures GROUP BY status;"

# Dig sessions
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT status, COUNT(*) FROM altair.mini_deep_digs GROUP BY status;"

# Stale dig check (all completed, regardless of age)
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT id, dig_topic, completed_at FROM altair.mini_deep_digs WHERE status='completed' ORDER BY completed_at DESC LIMIT 20;"

# Pending captures (should be 0 after scheduler runs)
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT id, priority, side_finding_title FROM altair.serendipity_captures WHERE status='captured' ORDER BY priority DESC;"
```

## Integration Run

```bash
cd /home/successbrian && python3 scripts/ecosystem_integration.py process
```

**Note:** Only processes digs completed in the last 24 hours. Old digs are silently skipped — check them directly with the stale dig query above.

## Files

- `/home/successbrian/scripts/ecosystem_integration.py` — Integration runner (process, hook-searxng)
- `/home/successbrian/scripts/serendipity_capture.py` — Capture API
- `/home/successbrian/scripts/mini_deep_dig_runner.py` — Round executor
- `/home/successbrian/scripts/serendipity_extractor.py` — SearXNG side-finding detector
