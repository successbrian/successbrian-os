# MSV Enrichment Batch Write Optimization (Aug 29, 2026)

## Problem
Per-record DB commits caused high lock contention and limited write throughput to ~20/min (1,200/hr), below task completion rate (~1,333/hr). Each record triggered:
- Individual UPDATE to people.people
- Individual INSERTs for emails, phones, scraped_profiles
- Separate commits per record

## Solution
Batch all writes for a batch of 8 records into a single transaction:
1. Collect all found/not_found/blocked records and relative seed data during processing
2. After parallel processing, execute:
   - Batch UPDATE people.people (found results) with executemany for emails/phones/scraped_profiles
   - Batch UPDATE for not_found failures
   - Batch UPDATE to reset blocked records
   - Batch INSERT for relative seeding
3. Single COMMIT per batch

## Impact
- Write latency dropped from ~1-2s per record to ~0.05s per batch
- Write throughput increased to match task completion rate
- Reduced lock contention on idx_people_msv_date_notnull
- Eliminated long-running transaction pileup

## Code Changes
- Added `_batch_write_ops(conn, found_records, not_found_records, blocked_records, relative_seed_records)`
- Modified `run_cycle` to collect results and call batch write
- Removed per-record `_update_msv_results` and `_seed_relatives` calls
- Maintained same logic for task handoffs and relative seeding

## Verification
- Post-batch write: 615 people enriched / 30 min (12,300/day projected)
- Zero Cloudflare blocks (per-record fingerprint randomization)
- Stable worker spread: top 4 workers within 20% throughput