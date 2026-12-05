# MSV Enrichment Chart Endpoint Fix — Aug 22, 2026

## Summary
Updated the MSV daily enrichment endpoint to include `verified_msv_enrich` task type alongside `msv_enrich`, correctly reflecting total MSV production.

## Problem
The dashboard was showing only ~339/day MSV production because it only counted `msv_enrich` tasks. The `verified_msv_enrich` tasks (which produce 10,000+/day) were excluded.

## Fix Applied
**File:** `/home/successbrian/dashboard-api/queries.py`

### Before
```python
GET_MSV_ENRICHMENT_DAILY = """
SELECT 
    DATE(completed_at) as date,
    COUNT(*) as msv_count,
    100 as goal
FROM people.tasks
WHERE task_type = 'msv_enrich'  -- Only msv_enrich
  AND status IN ('completed', 'done')
  ...
"""

GET_MSV_ENRICHED_TODAY = """
SELECT COUNT(*)
FROM people.tasks
WHERE task_type = 'msv_enrich'  -- Only msv_enrich
  ...
"""
```

### After
```python
GET_MSV_ENRICHMENT_DAILY = """
SELECT 
    DATE(completed_at) as date,
    COUNT(*) as msv_count,
    100 as goal
FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')  -- Both types
  AND status IN ('completed', 'done')
  ...
"""

GET_MSV_ENRICHED_TODAY = """
SELECT COUNT(*)
FROM people.tasks
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')  -- Both types
  ...
"""
```

## Result
- **MSV Today:** 10,678 (goal: 6,000) ✅
- **7-day trend:** 5/6 days > 6,000
- Dashboard now correctly shows total MSV production across both scraper types

## Verification
```bash
curl -s "https://bone-how-delays-mountains.trycloudflare.com/api/v1/leads/enrichment/msv/today/count"
# {"count": 10678}

curl -s "https://bone-how-delays-mountains.trycloudflare.com/api/v1/leads/enrichment/msv-daily?days=7"
# Returns 7-day data with 10,000+ daily counts
```

## Task Types Reference
| Task Type | Description | Scraper |
|-----------|-------------|---------|
| `msv_enrich` | Legacy MSV enrichment via task queue | Chromium/Firefox scrapers |
| `verified_msv_enrich` | Verified MSV with 1:1 profile mapping | Verified MSV scrapers (concurrent) |

Both write to `people.tasks` with `status IN ('completed', 'done')` and `completed_at` timestamps.