# MSV Enrichment Audit Pattern

Lightweight audit queries for the joint Altair+Lyra powwow. All queries run under 2 seconds against `people_unified`.

## Database Connection

```bash
psql -U successbrian -d people_unified
```

## Query 1: MSV Enrich Tasks by Status

```sql
SELECT status, COUNT(*) as count
FROM people.tasks 
WHERE task_type = 'msv_enrich'
GROUP BY status
ORDER BY count DESC;
```

Sample output (Aug 8, 2026):
```
pending      447,989  (65.7%)
failed       208,416  (30.6%)
completed     19,442  (2.9%)
done           3,042  (0.4%)
not_found      2,951  (0.4%)
in_progress       11  (<0.1%)
```

## Query 2: Last Successful MSV Result

```sql
SELECT MAX(msv_date) as last_success_date
FROM people.people
WHERE msv_result = 'found'
LIMIT 1;
```

Uses partial index. Returns timestamp or NULL if never succeeded.

## Query 3: Throughput Comparison (Last 24h)

```sql
-- Task-based pipelines
SELECT 'holehe_enrich' as pipeline, COUNT(*) as completions_24h
FROM people.tasks 
WHERE task_type = 'holehe_enrich' AND status = 'completed' 
  AND completed_at >= NOW() - INTERVAL '24 hours'
UNION ALL
SELECT 'vera_enrich', COUNT(*)
FROM people.tasks 
WHERE task_type = 'vera_enrich' AND status = 'completed' 
  AND completed_at >= NOW() - INTERVAL '24 hours'
UNION ALL
SELECT 'msv_enrich', COUNT(*)
FROM people.tasks 
WHERE task_type = 'msv_enrich' AND status = 'completed' 
  AND completed_at >= NOW() - INTERVAL '24 hours'
UNION ALL
-- Direct writes (Chromium scraper bypasses task queue)
SELECT 'msv_people_direct', COUNT(*)
FROM people.people 
WHERE msv_date >= NOW() - INTERVAL '24 hours';
```

Sample output (Aug 8, 2026):
```
holehe_enrich     48,919
msv_people_direct  47,371
vera_enrich        30,474
msv_enrich          1,141
```

## Query 4: Pipeline Health (Task Status Distribution)

```sql
-- msv_lookup (dead pipeline check)
SELECT status, COUNT(*) FROM people.tasks 
WHERE task_type = 'msv_lookup' GROUP BY status ORDER BY COUNT(*) DESC;

-- vera_enrich (health check)
SELECT status, COUNT(*) FROM people.tasks 
WHERE task_type = 'vera_enrich' GROUP BY status ORDER BY COUNT(*) DESC;

-- holehe_enrich (health check)
SELECT status, COUNT(*) FROM people.tasks 
WHERE task_type = 'holehe_enrich' GROUP BY status ORDER BY COUNT(*) DESC;
```

## Key Facts

- **people.people**: ~204M rows (estimated via `pg_class.reltuples`)
- **Indexes**: `idx_people_msv_date_notnull` on `msv_date WHERE msv_date IS NOT NULL` — use this filter to avoid full scans
- **Task types**: `msv_enrich`, `msv_lookup`, `holehe_enrich`, `vera_enrich` — NOT `holehe` or `vera`
- **msv_lookup is dead**: 1.87M tasks, 87.5% cancelled, only 530 ever completed

## Lyra's Process Audit (Aug 8, 2026)

19 MSV processes found:
- 4 working (producing 47K/24h)
- 4 dead-browser
- 4 misconfigured
- 3 blocked
- 2 idle
- 2 orphan
- 425K NULL-result records (30.7%)
- Throughput monitor broken
