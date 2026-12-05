# Aug 10, 2026 — Nashville→Fresno NPI Discovery Cycle

## Session Summary
- **Scout:** oliabo-nashville (cross-city for Fresno metro)
- **Event:** Dream Big Fresno — Aug 15, 2026
- **Pipeline:** oliabo_nashville | Source: nashville_search
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford + extended 75-mile radius

## Results — First Run (morning)
| Metric | Value |
|--------|-------|
| NPI providers checked | 4,992 |
| New leads after dedup | 4,114 |
| Successfully inserted | 4,114 |
| Pipeline total after cycle | 131,399 |
| Runtime | ~7 minutes |

## Results — Second Run (later same day)
| Metric | Value |
|--------|-------|
| NPI providers checked | 8,839 |
| New leads after dedup | 8,133 |
| Successfully inserted | 8,133 |
| Phones inserted | 8,128 |
| Pipeline linked | 8,133 |
| Pipeline total after cycle | 148,326 |
| Runtime | ~2 minutes |

### City Breakdown (second run, top 10)
| City | Count |
|------|-------|
| Fresno | 4,584 |
| Visalia | 1,110 |
| Madera | 666 |
| Clovis | 660 |
| Hanford | 423 |
| Tulare | 300 |
| Porterville | 62 |
| Chowchilla | 37 |
| Corcoran | 37 |
| Selma | 31 |

## Key Observations
- **Dedup behavior:** Despite 140K+ records in `oliabo_nashville`, `existing_people` for `source='nashville_search'` returned 0 rows. These leads are genuinely new for this source tag.
- **Orphaned reconciliation:** 0 orphaned leads found — all existing `nashville_search` records were already pipeline-linked.
- **A2A delivery:** Reports successfully sent to both `altair` and `meghan-alpha` (delivery: queue).
- **Taxonomy typo caught:** Initial script had `"acupuncturator"` instead of `"acupuncturist"` — fixed before execution. The template already has the correct spelling.

## Schema Fixes Applied

### people_unified.people Full Column List
The simplified 9-column INSERT example in the skill was WRONG. The actual table has 30+ columns:

```sql
\d people.people
-- first_name, last_name, source, sources, city, state, country,
-- whatsapp, primary_email, lead_score, msv_date, msv_result,
-- maigret_date, maigret_result, searxng_date, searxng_result,
-- tags, deceased, birthdate, extra_data, created_date, last_contact,
-- mlm_companies, status, occupation, smoker, diabetic, weightloss,
-- pain, interests, last_processed_by, enriched_at, relationship_to_deceased
```

### Column Order in VALUES Clause
Booleans (`smoker`, `diabetic`, `weightloss`, `pain`) must come BEFORE `interests` (text[]). The original INSERT had `false, false, false, ARRAY[]::text[]` which caused:
```
ERROR: column "pain" is of type boolean but expression is of type text[]
```

### Missing Columns
`relationship_to_deceased` (text, last column) must be included. Omitting it causes:
```
ERROR: INSERT has more target columns than expressions
```

## Chunk Size Fix
- 100-row chunks: FAILS with `argument list too long` on some environments
- 50-row chunks: WORKS reliably for full-column `people.people` INSERTs

## SearXNG Result
- 0 viable leads returned for Fresno wellness/MLM queries
- Engine unreliable for city-specific prospecting (returns non-local results, timeouts)
- NPI remains the primary reliable source for this territory

## A2A Hub Report
- Method: `message/send` with `from`, `to`, `message` params
- Delivery: confirmed HTTP 200, message_id `1786325238.6242976-7`
- Recipient: `altair`

## Key Files
- Script: `/tmp/nashville_fresno_discovery.py`
- A2A report: sent via curl to localhost:18087/rpc
