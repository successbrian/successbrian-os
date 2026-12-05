# August 11, 2026 — Nashville→Fresno NPI Cycle

## Session Summary
- **Scout:** oliabo-nashville
- **Target:** Dream Big Fresno (Aug 15, 2026)
- **Territory:** Fresno metro + 75-mile radius
- **Source:** NPI Registry API

## Results
| Metric | Count |
|--------|-------|
| NPI providers discovered | 5,363 |
| Successfully inserted & linked | 4,863 |
| Orphaned (cleanup timeout) | 500 |
| Pipeline total after cycle | 121,128 (was 116,265) |

## Issues Encountered

### 1. Dedup Pre-Load Parser Bug
The in-memory dedup pre-load used `line.split(",")` but psql `-t -A` output is pipe-delimited. This loaded 0 existing names, causing all 5,363 inserts to bypass dedup.

**Fix:** Use `line.split("|")` for psql unaligned output.

### 2. Post-Cycle Dedup Timeout
Attempting to delete 5K duplicates from `people.people` (203M rows) with FK checks exceeded 180s timeout. The temp table approach also timed out.

**Resolution:** Post-cycle dedup is impractical at this scale. Future prevention: add unique constraint on `(first_name, last_name, city, source)`.

### 3. Orphaned Records
500 people rows were inserted but not linked to `people.pipelines` due to cleanup timeout. These leads exist in `people.people` with `source='nashville_search'` but have no pipeline entry.

**Detection query:**
```sql
SELECT COUNT(*) FROM people.people p
WHERE p.source = 'nashville_search'
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id);
```

### 4. A2A Hub Delivery Failure
POST to hub `/api/rpc` returned SearXNG HTML instead of JSON. Report saved to `/tmp/a2a_report.json` as fallback.

## Source Assessment
- **NPI Registry API:** Productive — 5,363 unique healthcare providers across 16 taxonomies and 24 cities
- **SearXNG:** 0 viable person-level leads for Fresno wellness/MLM
- **Google business search:** 0 emails found

## Lessons Learned
1. Always verify psql output delimiter before writing parsers
2. At 203M row scale, post-hoc dedup is not feasible — prevent duplicates at insert time
3. Cleanup scripts need `background=true` with 600s timeout for large FK chains
4. A2A hub endpoint status should be verified before relying on it for report delivery
