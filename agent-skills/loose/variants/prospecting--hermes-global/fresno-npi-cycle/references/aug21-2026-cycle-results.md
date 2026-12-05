# Fresno NPI Extended-Taxonomy Cycle — Aug 21, 2026 Results

## Cycle Summary

| Metric | Value |
|--------|-------|
| Date | 2026-08-21 |
| Scout | oliabo-nashville |
| Source | NPI Registry API |
| Taxonomy scope | 18 extended clinical/specialty taxonomies |
| Cities | 25 (6 primary + 19 extended-radius, 75-mile range) |
| API calls | 468 |
| Providers returned | 2,814 |
| Filtered (LOCATION outside Fresno metro) | 309 (11%) |
| Deduped (existing NPI or name+city) | 1,974 |
| **Net-new candidates** | **531** |
| New people inserted (`people_unified.people`) | 531 |
| Phones inserted (`people.phones`) | 531 |
| Pipeline links (`oliabo_nashville`) | 531 |
| Pipeline total after cycle | 743,387 |
| Fresno metro in pipeline (25 cities) | 741,748 |
| A2A hub delivery | ✅ sent: true → altair |
| agent_reports delivery | ✅ INSERT 0 1 |

## Extended Taxonomies Probed

Core 16 wellness taxonomies (chiropractor, nutritionist, massage therapist, physician, etc.) yield 0 net-new — fully saturated. Extended clinical/behavioral health taxonomies that still produce:

- family medicine
- internal medicine
- pediatrics
- obstetrics
- emergency medicine
- preventive medicine
- addiction medicine
- clinical social worker
- marriage and family therapist
- mental health counselor
- community health
- behavioral medicine
- school psychologist
- endocrinologist
- dermatologist
- neurologist
- geriatric medicine
- sports medicine

## City Distribution (531 new leads)

| City | Count | Tier |
|------|-------|------|
| Fresno | 187 | Primary |
| Porterville | 73 | Extended |
| Visalia | 72 | Primary |
| Selma | 35 | Extended |
| Madera | 25 | Primary |
| Lemoore | 24 | Extended |
| Corcoran | 15 | Extended |
| Clovis | 15 | Primary |
| Hanford | 10 | Primary |
| Parlier | 10 | Extended |
| Coalinga | 10 | Extended |
| Chowchilla | 10 | Extended |
| Sanger | 8 | Extended |
| Kingsburg | 7 | Extended |
| Dinuba | 7 | Extended |
| Tulare | 6 | Primary |
| Kerman | 5 | Extended |
| Fowler | 4 | Extended |
| Lindsay | 3 | Extended |
| Farmersville | 2 | Extended |
| Exeter | 2 | Extended |
| Woodlake | 1 | Extended |

## Critical Fixes Applied

1. **`curl_json` missing `text=True`:** subprocess.run with `capture_output=True` returns bytes. The guard `r.stdout[0] != '{'` compares int 123 to str, always True — silently drops all API results. Fix: add `text=True` to subprocess.run.

2. **LOCATION city filtering:** NPI API `city=Fresno` matches MAILING address, not practice LOCATION. 11% of results had practice addresses outside Fresno metro (San Francisco, Modesto, Bakersfield, etc.). Fix: filter by `address_purpose == 'LOCATION'` against extended city whitelist.

3. **Pipeline linking timeout:** `NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline='oliabo_nashville')` on 742K-row table exceeds 300s. Fix: set `created_date = NOW()` in INSERT, then filter by `created_date >= NOW() - INTERVAL '5 min'` with batched `NOT EXISTS` + `LIMIT 5000`.

## Insert Pattern (Verified Working)

```sql
-- Insert with NOT EXISTS (people.people has no name+city unique constraint)
INSERT INTO people.people
(first_name, last_name, source, sources, city, state, country,
 primary_email, lead_score, status, occupation, extra_data, created_date)
SELECT * FROM (VALUES (...)) AS t(...)
WHERE NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE LOWER(p.first_name) = LOWER(t.first_name)
      AND LOWER(p.last_name) = LOWER(t.last_name)
      AND LOWER(p.city) = LOWER(t.city)
      AND p.source = 'nashville_search'
);

-- Link to pipeline using created_date filter
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country)
SELECT p.id, 'oliabo_nashville', 'suspect', p.lead_score, p.city, p.state, p.country
FROM people.people p
WHERE p.source = 'nashville_search'
  AND p.created_date >= NOW() - INTERVAL '5 minutes'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford',
                        'porterville','lemoore','orange cove','sanger','corcoran',
                        'chowchilla','exeter','dinuba','woodlake','kerman',
                        'lindsay','parlier','fowler','kingsburg','selma',
                        'farmersville','cutler','reynolds','three rivers')
  AND NOT EXISTS (
      SELECT 1 FROM people.pipelines pl
      WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville'
  )
LIMIT 5000;
```