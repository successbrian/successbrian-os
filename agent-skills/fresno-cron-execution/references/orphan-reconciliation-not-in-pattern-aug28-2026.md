# Orphan Reconciliation — NOT IN Subquery Pattern

## Problem

LEFT JOIN IS NULL against 200M+ row `people.people` times out (>60s). Even with LIMIT 500.

```sql
-- ❌ SLOW — LEFT JOIN IS NULL times out on 200M+ row table
INSERT INTO people.pipelines (...)
SELECT p.id, ...
FROM people.people p
LEFT JOIN people.pipelines pl ON p.id = pl.person_id AND pl.pipeline = 'oliabo_chicago'
WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulure','hanford')
  AND pl.id IS NULL
LIMIT 500;
```

## Solution (Aug 28, 2026 — Works up to ~800K pipeline rows)

Use `NOT IN` subquery against `people.pipelines` (which has `person_id` index and is much smaller).

```sql
-- ✅ FAST — NOT IN subquery completes in <2s per batch (pipeline < 800K rows)
INSERT INTO people.pipelines
  (person_id, pipeline, status, city, state, lead_score, entry_method, notes, date_entered, created_at)
SELECT p.id, 'oliabo_chicago', 'suspect', p.city, p.state, 50,
       'orphan_reconciliation_aug28', '{"orphan_reconciled": true}', NOW(), NOW()
FROM people.people p
WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_chicago')
LIMIT 500;
```

## ⚠️ Pitfall: NOT IN Times Out on 200M+ Row Table at Scale (Aug 30, 2026)

When the `people.people` table grows beyond ~250M rows AND the `people.pipelines` table exceeds ~878K rows, the NOT IN subquery pattern **times out** (>30s, killed by server) even with `LIMIT 500` or `LIMIT 100`.

**Root cause**: PostgreSQL evaluates the `NOT IN` filter against ALL rows matching the outer WHERE clause (state='CA' + city filter) BEFORE applying LIMIT. On a 200M+ row table, this means scanning millions of candidate rows and performing a hash anti-join against 878K+ pipeline IDs.

**Verified Aug 30, 2026**: Direct `NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_chicago')` against `people.people` timed out at 30s (memory_writer TCP) and 60s (successbrian socket). Temp table + NOT EXISTS completed in ~15s.

### Solution: Temp Table + NOT EXISTS with Indexed Anti-Join (Verified Aug 30, 2026)

```sql
-- Step 1: Source-filtered candidates (uses idx_people_source — fast, ~12s)
CREATE TEMP TABLE _candidates AS
SELECT id, city, state, lead_score
FROM people.people
WHERE state = 'CA'
  AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND source IN ('nashville_search', 'atlanta_search', 'meetup_sep2026', 'web_search_sep2026');
CREATE INDEX ON _candidates(id);

-- Step 2: Linked IDs from pipelines (fast — uses idx_pipe_name)
CREATE TEMP TABLE _linked AS
SELECT person_id FROM people.pipelines
WHERE pipeline = 'oliabo_chicago' AND person_id IS NOT NULL;
CREATE INDEX ON _linked(person_id);

-- Step 3: Orphan candidates (NOT EXISTS with index — indexed nested loop)
CREATE TEMP TABLE _orphans AS
SELECT c.id, c.city, c.state, c.lead_score
FROM _candidates c
WHERE NOT EXISTS (SELECT 1 FROM _linked l WHERE l.person_id = c.id);

-- Step 4: Insert in batches (no JOIN to people.people needed — data in _orphans)
DO $$
DECLARE
    batch_count INTEGER;
    total_inserted INTEGER := 0;
BEGIN
    LOOP
        INSERT INTO people.pipelines
          (person_id, pipeline, status, city, state, lead_score, entry_method, notes, date_entered, created_at)
        SELECT id, 'oliabo_chicago', 'suspect', city, state,
               GREATEST(COALESCE(lead_score, 0), 30),
               'orphan_reconciliation_aug30',
               '{"orphan_reconciled": true, "cycle": "2026-08-30"}'::jsonb,
               NOW()::date, NOW()
        FROM _orphans
        LIMIT 500;
        GET DIAGNOSTICS batch_count = ROW_COUNT;
        total_inserted := total_inserted + batch_count;
        EXIT WHEN batch_count < 500 OR batch_count = 0;
    END LOOP;
END $$;
```

**Why this works**: The source-filtered candidates temp table reduces the scan from 200M+ rows to ~158K. The `NOT EXISTS` with an indexed temp table uses an indexed nested loop anti-join (O(candidates × log(linked))) instead of a hash anti-join.

**Result (Aug 30, 2026)**: 158,675 candidates scanned, 0 orphans found — pipeline fully saturated.

## Critical: City Name Spelling

Use `'tulare'` (correct), NOT `'tulure'` (typo from older skills). The typo misses 31,147+ Tulare records.

```sql
-- ✅ CORRECT
LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')

-- ❌ WRONG — misses Tulare
LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulure','hanford')
```

## Pattern Selection Guide

| Pipeline Size | Table Row Count | Recommended Pattern |
|---------------|-----------------|---------------------|
| < 500K | < 200M | NOT IN subquery (simple, fast) |
| 500K–850K | ~200M | NOT IN subquery with LIMIT 500 |
| 850K+ | 200M+ | **Temp table + NOT EXISTS** (use this pattern) |

When in doubt, try NOT IN with LIMIT 10 first. If it times out at >30s, switch to the temp table approach.

## Results (Aug 28, 2026)

| Batch | New Links | Cumulative | Time |
|-------|-----------|------------|------|
| 1 | 500 | 500 | <2s |
| 2 | 500 | 1,000 | <2s |
| 3 | 500 | 1,500 | <2s |
| 4 | 500 | 2,000 | <2s |
| 5 | 500 | 2,500 | <2s |
| 6 | 500 | 3,000 | <2s |
| 7 | 109 | 3,109 | <2s |
| 8 | 0 | 3,109 | <2s |

**Total**: 3,109 new links (3,609 including casing duplicates). Orphan count was ~3,607 verified via pipelines-direct-query method.

## Results (Aug 30, 2026 — Full Saturation)

| Metric | Value |
|--------|-------|
| Candidates scanned | 158,675 |
| Sources checked | nashville_search, atlanta_search, meetup_sep2026, web_search_sep2026 |
| Linked person_ids | 878,657 |
| New orphans found | **0** |
| Pipeline status | FULLY SATURATED |

See `references/aug30-2026-pipeline-saturation-verification.md` for full cycle details.
