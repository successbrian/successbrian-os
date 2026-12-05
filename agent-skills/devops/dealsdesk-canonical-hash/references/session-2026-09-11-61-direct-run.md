# Direct-run evidence — 2026-09-11 CDT (61-row run)

## Preflight

Database: `ecosystem_central`, role `successbrian` on localhost.

All five required tables were present: `marketplace_listings`, `listing_hash_index`, `products`, `builds`, and `build_components`.

Eligible unindexed listings: **61**. Total listings: **40,281**.

## Execution

Command: `python3 backfill.py` from `/home/successbrian/collab/dealsdesk-canonical-hash` with no `LIMIT`.

Exact stdout:

```text
Batch 1: +61 rows (total 61)
No more rows. Done. Total: 61
Backfill complete. 61 listings processed.
```

Exit code: **0**. No `ERROR batch` line appeared.

## Database ground truth

- All-listing coverage query, including NULL-title listings: **0 unindexed**.
- Post-run total: **40,281**.
- Recent activity within five minutes: **61 rows**.
- Recent `MAX(parsed_at)`: `2026-09-11 05:01:03.975926-05`.

## Summary-log append and repair

The summary file ended in raw byte `0a` before the append, so one leading newline was appropriate. The first append produced an entry with an empty timestamp because the shell timestamp substitution was not validated before writing. The complete accumulating log was read, the malformed final entry was repaired with one exact-match patch, and the file was re-read. Final validation confirmed:

- timestamp matched `YYYY-MM-DD HH:MM:SS CDT`;
- processed count was 61;
- DB verdict was present;
- final byte was `0a`.

## Reusable lesson

Validate a generated timestamp before appending an accumulating run record. If an entry is malformed, read the complete log and repair it with one exact-match targeted edit; never append a duplicate.
