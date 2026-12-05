# Verification Pattern — DealsDesk Canonical Hash Backfill

Session-confirmed ground-truth queries to verify a clean backfill run.

## After running `backfill.py`, execute these queries against `ecosystem_central`:

### 1. Confirm all listings have hash index entries

```sql
SELECT COUNT(*) 
FROM marketplace_listings ml 
LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id 
WHERE lhi.listing_id IS NULL;
```
- **Expected:** `0` — no unindexed listings remain

### 2. Confirm recent activity in the hash index

```sql
SELECT COUNT(*), MAX(parsed_at)
FROM listing_hash_index
WHERE parsed_at >= now() - interval '5 minutes';
```
- **Expected:** Count reflects this run's activity; MAX(parsed_at) is within 5 minutes of run completion.
- **Caught-up caveat:** When the run processes 0 listings (system already caught up), this
  returns `0 |` (count 0, NULL max). That is expected and correct — not a failure.

### 3. Do NOT rely on wrapper logs as primary verification

- `backfill.log` and `backfill_run_summary.log` are maintained by the external cron wrapper
- When running `backfill.py` directly, these files may contain stale output from a previous cron run
- Always verify via DB queries (above) and the script's own stdout output

## Session Results Log

### 2026-09-04 20:58 CDT — Altair cron-run
- Script stdout: `No more rows. Done. Total: 0\nBackfill complete. 0 listings processed.`
- Exit code: `0`
- DB query 1 (unindexed): `0` — all 39,327 listings indexed
- DB query 2 (5-min freshness): `0 | NULL` — caught-up case, expected (NULL max)
- Current-state logs updated: `backfill_run_summary.log`, `last_run_summary.txt`, `last_run_output.txt`
- Session log: `backfill_20260904_205800.log`
- Note: background process reaped via `process(action='wait')`; `notify_on_complete` unsupported in cron-runner session; `wait` timeout clamped to ~180s.

### 2026-09-04 19:49 CDT — Altair manual run
- Script stdout: `No more rows. Done. Total: 0\nBackfill complete. 0 listings processed.`
- Exit code: `0`
- DB query 1 (unindexed): `0` — all 39,327 listings indexed
- DB query 2 (5-min freshness): `0` rows — caught-up case, expected (NULL max)
- Note: `backfill_run_summary.log` updated with `2026-09-04 19:49:26 CDT - Backfill complete. 0 listings processed.`

### 2026-09-04 01:32 CDT (prior)
- Script stdout: `Batch 1: +5 rows (total 5)\nNo more rows. Done. Total: 5\nBackfill complete. 5 listings processed.`
- Exit code: `0`
- DB query 1 result: `0` (all listings indexed)
- DB query 2 result: `5 rows, MAX(parsed_at)=2026-09-04 01:32:55.39644-05`
- Run log saved: `backfill_run_20260904_0132.log`