# August 21, 2026 — NPI Edge Taxonomy Discovery

## Context
Core NPI taxonomies fully saturated for Fresno metro (0 new across 4,481+ providers tested).
Probed 8 edge taxonomies across 6 cities to find additional wellness/healthcare providers.

## Edge Taxonomies Tested

| Taxonomy | Fresno | Clovis | Madera | Visalia | Tulare | Hanford | Total API | New Inserted |
|----------|--------|--------|--------|---------|--------|---------|-----------|-------------|
| community health worker | 200 | 48 | 11 | 52 | 13 | 36 | 360 | 0 |
| health educator | 25 | 4 | 8 | 126 | 30 | 2 | 195 | 15 |
| sports medicine | 20 | 7 | 1 | 3 | 0 | 2 | 33 | 3 |
| preventive medicine | 21 | 1 | 1 | 2 | 0 | 4 | 29 | 2 |
| addiction medicine | 12 | 2 | 2 | 3 | 0 | 3 | 22 | 1 |
| rehabilitation counselor | 11 | 3 | 6 | 0 | 0 | 0 | 20 | 0 |
| occupational medicine | 10 | 0 | 0 | 0 | 0 | 1 | 11 | 1 |
| home health aide | 7 | 1 | 2 | 0 | 7 | 1 | 18 | 13 |

## Key Findings
- 688 total API results across 48 queries
- 119,545 existing NPI numbers cross-checked
- 525 candidates not in existing NPI set (overlapping taxonomy queries)
- Only 17 truly new leads inserted (rest already in people_unified from prior cycles)
- Community health worker was highest-yield (269 new candidates checked, but 0 truly new — saturated)
- Home health aide yielded most new inserts (13/13)
- Health educator second-highest (15/168)

## 17 New Leads Inserted (city breakdown)

| City | Count |
|------|-------|
| Fresno | 9 |
| Visalia | 1 |
| Clovis | 1 |
| Madera | 2 |
| Hanford | 1 |
| Tulare | 3 |

## Connection Pattern (Cron-Safe)
- Uses `psql -h 127.0.0.1 -U memory_writer -d people_unified` with `PGPASSWORD` env var
- Does NOT use psycopg2 (peer auth fails for postgres user in cron mode)
- Single psql session via `-f script.sql` for temp table + \copy + INSERT + pipeline link

## Saturation Status Post-Cycle
- Core NPI taxonomies: SATURATED
- Edge NPI taxonomies: SATURATED (0 new from 617 checked)
- Web discovery sources: ALL BLOCKED in cron mode
