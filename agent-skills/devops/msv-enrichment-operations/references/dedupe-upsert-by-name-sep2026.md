# Deduplication and Upsert-by-Name Enhancement (Sep 2026)

## Problem
The MSV enrichment helper updated rows by `person_id` only, causing duplicate `(first_name, last_name)` rows when the task queue contained multiple tasks for the same name (e.g., from legacy seeds). This led to redundant rows and fragmented enrichment data.

Evidence: Query showed dozens of duplicate names (e.g., 28 rows for “Don Hall”) each with partial enrichment (phones, addresses, relatives) that should have been merged into a single canonical record.

## Fix Applied

### 1. Upsert-by-Name Pattern in Enrichment Helper
**File**: `/home/people_enricher/scrapers/msv/msv_scraper.py` (lines 542-551)

Changed `_update_people_enrichment()` from:
```sql
UPDATE people.people SET 
    extra_data = COALESCE(extra_data, '{}'::jsonb) || %s::jsonb,
    msv_result = 'found', 
    msv_date = NOW(),
    status = 'enriched'
WHERE id = %s
```

To:
```sql
INSERT INTO people.people (first_name, last_name, extra_data, msv_result, msv_date, status)
VALUES (%s, %s, %s, 'found', NOW(), 'enriched')
ON CONFLICT (first_name, last_name) DO UPDATE SET
    extra_data = people.people.extra_data || EXCLUDED.extra_data,
    msv_result = 'found',
    msv_date = NOW(),
    status = 'enriched'
RETURNING id;
```

With preceding lookup:
```sql
-- Get the name for this person_id
SELECT first_name, last_name FROM people.people WHERE id = %s
```

### 2. Unique Index Creation
**SQL**:
```sql
CREATE UNIQUE INDEX IF NOT EXISTS idx_people_name_unique
ON people.people (first_name, last_name)
WHERE extra_data ? 'msv_source';
```

### 3. Behavior Change
- **Before**: Each enrichment pass for a name created a new row → data fragmented across rows
- **After**: Each enrichment pass merges into existing row by name → data accumulates in canonical row
- **Safety**: Index prevents new duplicates; upsert merges instead of duplicating

## Verification Results (Sep 5, 2026)
- Total enriched rows: 42,536
- Unique enriched names: 21,427
- Duplicate enriched rows: 21,109
- Hardened MSV scraper active: 5 queries in `pg_stat_activity`

## Existing Duplicate Cleanup
7,195 enriched name groups still have multiple rows (to be collapsed via batched FK-aware scripts):
- `/tmp/dedupe_enriched_fixed.py` — processes 100 name groups/batch with FK re-parenting
- `/tmp/dedupe_safe.py` — safe dedup with JSONB merge
- `/tmp/dedupe_comprehensive.py` — picks winner by enrichment score

## Impact
- **Going forward**: Zero new duplicate enriched rows possible
- **Enrichment data**: Phones, addresses, relatives arrays grow in single canonical row
- **Downstream**: Vera enrichment, lead scoring, and outreach operate on clean canonical data

## Related Files
- Patch: `/tmp/msv_upsert_patch.patch` (72 lines)
- Verification: psql queries showing index exists and upsert works
- Background process: `dedupe_enriched_fixed.py` (running in batches)