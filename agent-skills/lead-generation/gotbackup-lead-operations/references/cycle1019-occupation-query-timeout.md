# Cycle #1019 — Occupation Query Timeout Workaround

## Problem
`people.people` has ~2.8M rows and **no index on `occupation`**. A query filtering by `status='new'` plus `occupation ILIKE '%...%'` times out at 30s and even at 120s.

## Root Cause
PostgreSQL must perform a full table scan for each `ILIKE` with a leading wildcard. With 2.8M rows and no supporting index, this exceeds the query timeout.

## Fix
Constrain by `source` first. The `people_new_source_idx` indexes `source`, so an equality filter on `source` reduces the working set to a few thousand rows. After that filter, `occupation ILIKE` completes in <1s.

```python
# GOOD — source filter uses index, then occupation filter on small set
cur.execute("""
    SELECT id, first_name, last_name, occupation, city, state, primary_email, source
    FROM people.people
    WHERE status = 'new'
      AND source IN ('web_search', 'multi_source', 'prospect_research', ...)
      AND (occupation ILIKE '%realtor%' OR ...)
    ORDER BY created_date DESC LIMIT 30
""")
```

**Bad**: full-table `status='new'` + `occupation ILIKE` without source filter.

## Verified Sources with Good Yield
- `web_search`, `multi_source`, `prospect_research`, `six_state_scraper`, `im_locator`, `noomii`

## Verification
- Query completed in ~2s with 9 leads returned
- Total leads file updated to 2,561

## Production State (Cycle #1019)
- **Total leads**: 2,561
- **New this cycle**: 9 leads (IDs 274435635–231312857)
- **Primary professions**: Massage Therapist, Yoga Instructor, Wellness Coach, Physician Assistant
