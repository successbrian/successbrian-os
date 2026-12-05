# Ranker Self-Cleanup Patch — Implementation & Verification (Sep 5 2026)

## What Changed
`rank_infra.py --all-pending` branch (lines 999–1032) now runs **two self-cleanup DELETEs**
immediately after the UPSERT batch commits. No external audit step required for cleanup.

## Exact DELETE Logic (from the patched script)
```python
# (1) Dead listings (status != 'active') left by ANY source
#     UNSCOPED on scraped_via per Sep 1 finding: ebay_browse_api rows also
#     land in infra_rankings and the old infra_sourcing-scoped DELETE missed them.
DELETE FROM infra_rankings r USING marketplace_listings l
WHERE r.listing_id = l.id AND l.status <> 'active';

# (2) Stale rows from prior runs (>1h old), scoped to infra_sourcing
#     so we don't clobber other sources' in-progress rankings.
DELETE FROM infra_rankings r USING marketplace_listings l
WHERE r.listing_id = l.id
  AND l.scraped_via = 'infra_sourcing'
  AND r.ranked_at < NOW() - interval '1 hour';
```

## Why Two Statements (Sep 1 Finding)
- `ebay_browse_api` listings **also write** to `infra_rankings` (not just `infra_sourcing`).
- Old audit recipe scoped BOTH DELETEs to `l.scraped_via = 'infra_sourcing'`.
- Result: dead `ebay_browse_api` rows survived cleanup (Sep 1 run left 3 `dropped` + 1 stale `active` HOLD).
- Fix: dead-listing DELETE is **unscoped** (catches all sources); stale-prior-run DELETE stays **scoped** to `infra_sourcing` (avoids wiping other sources' live runs).

## Privilege Check
`successbrian` **owns** `public.infra_rankings` (`tableowner = successbrian`, `has_table_privilege(..., 'DELETE') = t`). The ranker cron runs as `successbrian` on `localhost` — DELETE succeeds without `sudo -u postgres` handoff. The `memory_writer` role (used by other agents) lacks DELETE and would fail; that's why the old audit recipe required `sudo -u postgres`.

## Verification Method (Ad-Hoc, Not Suite)
A one-shot ROLLBACK transaction script (`/tmp/hermes-verify-rankinfra-cleanup.py`) that:
1. `py_compile` the patched file → clean
2. Inserts three test rows in a single txn:
   - `TEST_DEAD_ID` + rank on `status='sold'` listing
   - `TEST_STALE_ID` + rank with `ranked_at = NOW() - 2h` on active listing
   - `TEST_FRESH_ID` + rank with `ranked_at = NOW()` on active listing
3. Executes the **exact two DELETEs** from the patch as `successbrian`
4. Asserts:
   - dead-listing DELETE rowcount ≥ 1
   - stale-prior-run DELETE rowcount ≥ 1
   - dead rank GONE, stale rank GONE, fresh rank SURVIVES
   - no privilege error
5. ROLLBACK → live DB byte-for-byte unchanged

All 5 assertions passed (exit 0).

## Output Signal
The ranker now prints after every `--all-pending` run:
```
Post-run cleanup: purged N dead + N stale rows.
```
Zeroes are normal (no stale/dead rows this run); non-zero confirms cleanup fired.

## Related Files
- `references/infra-ranker-post-run-audit.md` — follow-up marked ✅ RESOLVED
- `references/infra-ranker-audit-findings-aug29.md` — corrected schema & dedup extraction
- `references/infra-ranker-status-filter.md` — original status filter & cleanup SQL

## When to Re-Verify
- Schema changes to `infra_rankings` or `marketplace_listings`
- New scraped_via source starts writing to `infra_rankings`
- Cron user/role changes away from `successbrian`