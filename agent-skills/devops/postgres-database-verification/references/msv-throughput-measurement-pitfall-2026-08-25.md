# MSV Throughput Measurement Pitfall — Aug 25, 2026

## What happened

Agent asked: "how well is MSV scraping doing?" and attempted to verify by querying
`public.msv_results` (the MSV results staging table). That table had **8,280 rows, all from
June 22, 2026** — zero records written today.

Meanwhile, the `msv_spotcheck.py` cron script was reporting 12,000+ completions today and
all 20 scrapers running healthy. The disconnect: the spot check does NOT query `msv_results`.
It queries `people.tasks` (schema `people`), specifically:

```sql
SELECT COUNT(*) FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')
  AND status IN ('completed', 'done')
  AND completed_at >= CURRENT_DATE
```

## Root cause

There are **two independent scraper types** — regular MSV scrapers and Verified MSV scrapers:

1. **Regular MSV scrapers** (`msv-scraper@1-20`): write results to `people.people.msv_date`
   and mark `people.tasks` entries as completed. They do NOT write to `public.msv_results`.
2. **Verified MSV scrapers** (`verified-msv-scraper@1-8`): write directly to `people.people`,
   `people.personal_connections`, `people.phones`, `people.emails`, `people.scraped_profiles`.
   They also do NOT write to `public.msv_results`.

The `public.msv_results` table is a STALE staging table from an older pipeline iteration
(last updated June 22, 2026). It has columns for `relatives`, `social_links`, `emails`,
`phones`, `addresses` — all populated for old records — but no current scraper writes to it.

## The fix

**To measure MSV scraping throughput, query `people.tasks` — NOT `public.msv_results`.**

```sql
-- Daily completions (correct method)
SELECT COUNT(*) FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')
  AND status IN ('completed', 'done')
  AND completed_at >= CURRENT_DATE;

-- Hourly rate (last hour)
SELECT COUNT(*) FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')
  AND status IN ('completed', 'done')
  AND completed_at >= NOW() - INTERVAL '1 hour';

-- Pending queue
SELECT COUNT(*) FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')
  AND status IN ('pending', 'processing');
```

**To analyze relatives/connections, query `people.personal_connections` — NOT `public.msv_results`.**

```sql
-- Check what sources are writing connections
SELECT source, COUNT(*) FROM people.personal_connections GROUP BY source ORDER BY COUNT(*) DESC;

-- Check today's relative cascade (from verified MSV scrapers)
SELECT COUNT(*) FROM people.people WHERE status = 'msv_pending';
```

## Key schema discovery queries

```sql
-- Find all schemas in people_unified
SELECT schemaname FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') GROUP BY schemaname;

-- Find all table names containing "tasks" (there are TWO: people.tasks and pipeline.tasks)
SELECT schemaname, tablename FROM pg_tables WHERE tablename = 'tasks';

-- Inspect columns before writing SQL
\d people.tasks
```

## PITFALL

`people.tasks` and `pipeline.tasks` are different tables in different schemas.
Always specify the schema. Writing `FROM tasks` without a schema prefix will resolve
to whichever `search_path` entry matches first — which may not be the table you intend.

## Daily target
**15,000 enriched profiles per day** (not the obsolete 6,000/day figure from the
msv-diagnostic skill). At 600-650/hr across 20 scrapers + 8 verified scrapers,
the fleet produces ~1,400/hr → ~33K/day projected capacity. The bottleneck is
enrichment throughput (holehe/vera_enrich), not MSV scraping itself.

## Connection match rate as of Aug 25
- 8.5M `msv_verified` connections in `people.personal_connections`
- Only 38.4% have `connected_person_id` populated (name matched to existing person)
- 61.6% are name-only strings — relative names not yet resolved to person IDs
- 12,431 new `msv_pending` people created today (relative cascade working)
