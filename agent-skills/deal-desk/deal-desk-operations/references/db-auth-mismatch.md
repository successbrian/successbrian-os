# DB Auth Mismatch: Cron Environment vs Alpha SBOS

**Date**: 2026-09-17
**Status**: Confirmed root cause + verified fix

## Problem

Cron jobs under `/home/successbrian/.hermes/profiles/altair/cron/jobs.json` that use `lib/db_connect.py` fail with:

```
psycopg2.OperationalError: connection to server at "100.118.53.47", port 5432 failed: FATAL:  password authentication failed for user "altair"
```

## Root Cause

The cron execution environment has `DB_USER=altair` (and `DB_HOST=100.118.53.47`, `DB_NAME=ecosystem_central`, `DB_PASSWORD=Writer2026X`). However, the `altair` user does NOT exist on Alpha SBOS. Only `memory_writer` authenticates there with `Writer2026X`.

`lib/db_connect.py` defaults to `memory_writer`/`Writer2026X` for Alpha SBOS (lines 38-42), but the env var `DB_USER=altair` overrides the default.

## Verified Fix

Run with explicit override:
```bash
cd /home/dealsdesk/scripts && DB_USER=memory_writer python3 lib/librarian.py
```

Result: All 6 librarian functions completed successfully — 0 duplicates, 0 conflicts, 0 stale items, 88 Brian todos pending, 7 AI tasks, 4 SBOS tasks routed.

## Contributing Factor

The `PGPASSWORD` env var in the cron context was also corrupted (multi-line value containing multiple passwords concatenated). This suggests the container/cron infrastructure injects these vars at a level we can't easily modify from within the session.

## Affected Jobs

- Cron job `389f3e015b3c` ("librarian") — runs every 2 hours, references missing skill `deal-desk-operations`
- Any other cron job using `lib/db_connect.py` that connects to Alpha SBOS
