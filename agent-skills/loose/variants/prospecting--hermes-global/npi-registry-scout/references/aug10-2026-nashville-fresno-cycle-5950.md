# Aug 10, 2026 — Nashville→Fresno NPI Discovery Cycle (5,950 leads)

## Session Summary
- **Scout:** oliabo-nashville (cross-city for Fresno metro)
- **Event:** Dream Big Fresno — Aug 15, 2026
- **Pipeline:** oliabo_nashville | Source: nashville_search
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford + extended 75-mile radius
- **Runtime:** ~3 minutes NPI + 1 minute linking

## Results
| Metric | Value |
|--------|-------|
| NPI providers checked | ~2,974 unique after dedup |
| New leads inserted | 5,950 |
| Pipeline total after cycle | 140,193 |
| Errors | 0 |

### City Breakdown (new leads)
| City | Count |
|------|-------|
| Fresno | 2,358 |
| Visalia | 1,206 |
| Clovis | 690 |
| Madera | 576 |
| Hanford | 470 |
| Tulare | 306 |
| Extended radius | 394 |

## Critical Fix: Integer PK Pipeline Linking

### Problem
`people.people.id` is `integer` (serial), not `uuid`. The pattern from earlier skill docs used:
```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT id, 'oliabo_nashville', 'suspect'
FROM unnest(ARRAY[235214456, 235214457]::uuid[]) AS id
ON CONFLICT DO NOTHING;
```
This fails with:
```
ERROR: cannot cast type integer to uuid
```

### Fix
Use direct `VALUES` with integer IDs:
```python
rows = ", ".join([f"({pid}, '{PIPELINE}', 'suspect')" for pid in chunk])
sql_link = f"""
INSERT INTO people.pipelines (person_id, pipeline, status)
VALUES {rows}
ON CONFLICT DO NOTHING;
"""
```
Chunk at 500 rows per INSERT.

## Dedup Query Must Match Exact Source

### Problem
The in-memory dedup pre-loader returned 0 existing records because it filtered on `source = 'nashville_search'`, but existing records in the pipeline used different source tags (`npi_fresno_discovery`, etc.).

### Fix
Before writing the dedup query, verify what source values actually exist:
```sql
SELECT source, COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
GROUP BY source ORDER BY COUNT(*) DESC LIMIT 10;
```
Then match the exact source string in the dedup query.

## Supplemental Discovery Results

### SearXNG
- 510 candidate URLs from 13 queries
- 421 unique after dedup
- 5 emails extracted (jesse@fresnofitnesstrainer.com, hello@theatlasheart.com, info@crossfitmerced.com, info@mpstorch.com, info@paperbooks.org)
- Quality: mostly business/institutional emails, low yield for person-level leads
- Confirms NPI remains primary source

### Direct Site Visit
- fresnofitnesstrainer.com — Jesse Pichardo (Fresno fitness trainer)
- Already in pipeline (2 records)
- Email: jesse@fresnofitnesstrainer.com
- Phone: (559) 354-3190

## A2A Hub Report
- Method: `message/send` with `from`, `to`, `message` params
- Delivery: confirmed HTTP 200, message_id `1786367825.4745493-10`
- Recipient: `altair`

## Key Files
- Script: `/tmp/npi_fresno_cycle_nashville.py`
- Pipeline linker: `/tmp/link_pipeline_int.py`
- A2A report: sent via curl to localhost:18087
