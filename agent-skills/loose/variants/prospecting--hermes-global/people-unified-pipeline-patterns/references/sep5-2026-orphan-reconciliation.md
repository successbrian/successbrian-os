# Sep 5, 2026 — Oliabo Chicago Search Cycle Orphan Reconciliation

## Fast NOT IN Pattern for Orphan Reconciliation

When NPI is fully saturated (0 new leads across all taxonomies/cities), orphan reconciliation is the highest-yield pivot.

**The Problem:** `NOT EXISTS (SELECT 1 FROM people.people p WHERE ...)` against 200M+ row table times out.

**The Solution:** Use `people.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = '...')` — queries the ~900K row pipelines table instead.

```sql
-- oliabo_chicago pipeline (Sep 5, 2026)
INSERT INTO people.pipelines
    (person_id, pipeline, status, lead_score, city, state, country, entry_method,
     date_entered, created_at, updated_at)
SELECT p.id, 'oliabo_chicago', 'suspect', COALESCE(p.lead_score, 50),
       LOWER(p.city), p.state, 'US',
       'orphan_reconciliation_chicago_search_sep05',
       NOW(), NOW(), NOW()
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford',
      'orange cove','lemoore','coalinga','sanger','corcoran','chowchilla',
      'porterville','exeter','dinuba','woodlake','kerman','lindsay','parlier',
      'fowler','kingsburg','selma','farmersville','cutler')
  AND p.id NOT IN (
      SELECT person_id FROM people.pipelines
      WHERE pipeline = 'oliabo_chicago' AND person_id IS NOT NULL
  )
ON CONFLICT DO NOTHING;
```

**Result:** 1,560 linked in 64s. Pipeline grew 917,770 → 919,330.

**Performance:** NOT IN subquery on pipelines table: ~5s. Equivalent NOT EXISTS on people table: 60s+ timeout.

## Applicability
This pattern works for ANY pipeline targeting Fresno metro:
- `oliabo_atlanta` (12 linked Sep 5)
- `oliabo_chicago` (1,560 linked Sep 5)  
- `oliabo_nashville` (similar yield expected)

The `people.pipelines` table is the fast path regardless of pipeline name.