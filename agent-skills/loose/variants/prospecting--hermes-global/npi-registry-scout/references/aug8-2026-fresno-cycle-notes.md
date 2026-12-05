# Aug 8, 2026 — Fresno Metro NPI Discovery Cycle

## Session Context
Adapted the Nashville search cycle for Fresno metro (Dream Big Fresno, Aug 15, 2026).
Cron-mode execution with Tirith constraints (no SearXNG, no execute_code, no A2A raw IP).

## What Worked
- NPI Registry API via `curl` subprocess: 8,836 providers checked, 8,134 inserted
- 16 wellness taxonomies across 6 primary cities + 20 extended-radius cities
- All 8,134 leads linked to `pipeline='oliabo_nashville'` with `source='nashville_search'`
- `people.people` batch INSERT with `ON CONFLICT DO NOTHING` (no RETURNING needed for count)
- Pipeline link via `created_date >= NOW() - INTERVAL '5 minutes'` subquery

## What Failed / Needed Fixes
1. **Batch INSERT RETURNING id failed silently on ON CONFLICT** — when a row already exists, RETURNING returns nothing. With 141 rows, we got 142 returned IDs because some were dupes across taxonomy pages. Fix: post-insert dedup CTE.
2. **Phone VALUES list exceeded Postgres argument limit** — `INSERT ... VALUES ('...','...',...)` with 8K+ rows triggers `argument list too long`. Fix: chunk phone inserts to ≤500 rows, or skip phones for this cycle.
3. **FK constraint blocks DELETE on people before pipelines** — `pipelines_person_id_fkey` has `ON DELETE NO ACTION`. Must delete from `pipelines` first, then `people`.
4. **Pre-load dedup didn't catch cross-source dupes** — existing pipeline had 0 records (first run), but within the same run, providers appeared in multiple taxonomy queries. The `seen` set caught same-name dupes but different-city variants (same person, different LOCATION city) slipped through. Fix: dedup by (first_name, last_name, city).

## Verified Schema Facts
- `people.people` has NO unique constraint on (first_name, last_name, city)
- `people.people` has NO `notes` column
- `people.people` HAS `lead_score` column (smallint)
- `people.pipelines` has FK to `people.people(id)` with `ON DELETE NO ACTION`
- `people.pipelines` has NO unique constraint on (person_id, pipeline)
- `people.emails` has `UNIQUE(person_id, email)` — this DOES work for dedup
- `people.emails` uses `validation_status` TEXT, not `verified`

## City Breakdown (Top 10)
Fresno: 4585 | Visalia: 1110 | Madera: 666 | Clovis: 661 | Hanford: 422 | Tulare: 300 | Porterville: 62 | Chowchilla: 37 | Corcoran: 37 | Selma: 31

## Pipeline Count After Cycle
- `oliabo_nashville` pipeline: 16,043 total
- `nashville_search` source in that pipeline: 16,043
- All new records: `status='suspect'`, `lead_score=50`
