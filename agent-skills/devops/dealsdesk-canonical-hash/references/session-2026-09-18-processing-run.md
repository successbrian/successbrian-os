# Sep 18, 2026 — Processing Run (Small-Batch)

Preflight: 3 unindexed of 40,535 total listings.

## Run Result

- Batches: 1 (+3 rows)
- Stdout: `Batch 1: +3 rows (total 3)` → `No more rows. Done. Total: 3` → `Backfill complete. 3 listings processed.`
- Exit code: 0
- ERROR batch lines: none

## DB Ground Truth

- All-listing coverage: 0 unindexed
- Recent activity: 3 rows, parsed_at `2026-09-18 06:28:36.04046-05` within 5 min
- Post-run total: 40,535 (unchanged from preflight)

## Entry Validation

Used temp-file Python script (`/tmp/hermes-verify-hash.py`) for entry validation — the processing-run entry contains a pipe `|` in `parsed_at` but no em dash. Confirmed the temp-file approach works for both processing entries and caught-up entries.

## Key Takeaway

Small-batch processing run follows the same evidence contract as large batches. The processing-run summary-log entry format (`COUNT|MAX within 5 min.`) worked as documented. Preflight eligible count matched processed count (3=3) — but per the skill's warning, this is not guaranteed; new listings can arrive between preflight and execution.
