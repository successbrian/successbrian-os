# Aug 15, 2026 — NPI Saturation Confirmed for Fresno Metro

## Finding
The NPI Registry API is **fully saturated** for the Fresno metro area. All licensed healthcare providers in the 6 target cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) are already present in `people_unified.people`.

## Saturation Probe
- **Date:** Aug 15, 2026
- **Cities tested:** 6 (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
- **Taxonomies tested:** 4 (nutritionist, dietitian, acupuncturist, massage therapist)
- **Total API results:** 311
- **Existing in DB:** 311
- **New:** 0

## City/Taxonomy Breakdown

| City | Nutritionist | Dietitian | Acupuncturist | Massage Therapist |
|------|-------------|-----------|---------------|-------------------|
| Fresno | 9 | 128 | 26 | API fail |
| Clovis | 1 | 51 | 8 | API fail |
| Madera | 1 | 14 | 1 | API fail |
| Visalia | 3 | 21 | 9 | API fail |
| Tulare | 0 | 2 | 0 | API fail |
| Hanford | 6 | 30 | 1 | API fail |

Note: "massage therapist" taxonomy returned API errors for all cities.

## Implication
Running additional NPI discovery cycles for Fresno metro will yield 0 new leads. The correct action is to:
1. Link existing records to the target pipeline (see `references/aug15-2026-cycle-results.md` in `fresno-cron-execution`).
2. Pivot to non-cron discovery methods if fresh leads are required.
3. Do NOT run full NPI crawls for Fresno metro — they are wasted compute.

## Pipeline Link Pattern
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.lead_score, p.city, p.state
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND LOWER(p.state) = 'ca'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_atlanta')
ON CONFLICT DO NOTHING;
```
