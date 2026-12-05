# Direct-run evidence — 2026-09-11 CDT

This session validated the manual verification path when `scripts/verify_backfill.sh` is absent.

## Preflight

Database: `ecosystem_central`, role `successbrian` on localhost.

All five required tables were present:

- `marketplace_listings`
- `listing_hash_index`
- `products`
- `builds`
- `build_components`

Eligible unindexed listings: **51**. Total listings: **40,219**.

## Execution

Command: `python3 backfill.py` from `/home/successbrian/collab/dealsdesk-canonical-hash` with `LIMIT = None`.

Exact stdout:

```text
Batch 1: +51 rows (total 51)
No more rows. Done. Total: 51
Backfill complete. 51 listings processed.
```

Exit code: **0**. No `ERROR batch` line appeared.

## Database ground truth

- All-listing coverage query (including NULL-title listings): **0 unindexed**.
- Post-run total: **40,219**.
- Recent activity within five minutes: **51 rows**.
- Recent `MAX(parsed_at)`: `2026-09-11 01:17:56.16739-05`.

## Summary-log evidence

`backfill_run_summary.log` ended in raw byte `0a` before and after the append. Because it already had a trailing newline, the entry was appended with one leading newline using `printf`, not `patch` or `write_file`.

The appended entry records 51 processed listings, exit code 0, zero unindexed of 40,219 total, and the recent parsed-at count/max.

## Reusable lesson

For a direct run, treat the script stdout and DB queries as the evidence of record. Do not modify wrapper-owned `backfill.log`; verify the summary file's raw trailing byte before choosing one versus two leading newlines for the append.
