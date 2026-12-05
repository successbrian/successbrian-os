# Silent Insert Failure Pattern

Discovered 2026-09-18. Applies to ANY pipeline using `INSERT ... ON CONFLICT DO NOTHING` with a blind counter pattern.

## The Problem

`insert_marker()` catches all DB exceptions internally and returns void. Caller functions do `inserted += 1` after calling `insert_marker`, regardless of whether the write actually succeeded.

**Real incident**: `sb_financial_market_markers.py` reported "39 markers ingested" at 2026-09-18T17:22 UTC but 0 rows landed in the DB. All 39 attempts hit existing unique constraint `uk_marker_digest` and were silently skipped by `ON CONFLICT DO NOTHING`.

## Detection

After any ingestion run, verify actual writes:
```sql
SELECT COUNT(*) FROM market_markers WHERE created_at > NOW() - INTERVAL '5 minutes';
```
If this is 0 but the script reported N inserts, you have a silent failure.

## Fix

1. Make `insert_marker` return 1 (written), 0 (skipped), or -1 (error)
2. Change callers from `inserted += 1` to `inserted += insert_marker(...)`
3. Use `RETURNING id` in the INSERT to capture actual writes
4. For freshness-sensitive pipelines, change `ON CONFLICT DO NOTHING` to `ON CONFLICT (...) DO UPDATE SET ...` so re-runs update instead of skip

## General Rule

Any `INSERT ... ON CONFLICT DO NOTHING` MUST distinguish attempted vs actual writes. Never report a count from a blind counter — always track from the DB's perspective.
