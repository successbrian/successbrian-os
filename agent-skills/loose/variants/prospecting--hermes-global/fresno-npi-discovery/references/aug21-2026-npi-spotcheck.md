# Aug 21, 2026 NPI Spot-Check — Fresno Metro

## Saturation Confirmed (100% dup rate)

**Query set**: 3 cities × 3 taxonomies = 9 API queries
- Cities: Fresno, Clovis, Visalia
- Taxonomies: chiropractor, nutritionist, massage therapist

**Results**:
- Total fetched: varies per taxonomy (6–200 results each)
- Total existing: 201
- Total new: **0**

**Cross-check**: Previous spot-checks (Aug 17–20) confirmed same pattern:
- Aug 17: 102 queries → 7,532 fetched → 0 new
- Aug 18: 102 queries → 6,240 fetched → 0 new
- Aug 19: 30 queries × 6 cities × 5 taxonomies → 606 existing, 0 new
- Aug 20: 6 queries → 221 fetched, 221 existing, 0 new
- Aug 21: 36 queries × 6 cities × 6 taxonomies → 1,814 existing, 0 new

## Interpretation

When `existing / fetched > 0.90` across multiple cycles, the pipeline is saturated. Do not run broad NPI crawls expecting net-new inserts for the `nashville_search` or `atlanta_search` source tags in Fresno metro.

## Recommended Action

Instead of NPI discovery, **link existing unlinked Fresno metro people** to the target pipeline. As of Aug 21, 2026, there were **412,164 unlinked** Fresno metro people across 16 sources — all successfully linked to `oliabo_nashville` in two pipeline-linking cycles (R2 + R3), bringing the total to **724,636** with **0 remaining unlinked**.

## NPI API v2.1 Corrections (Aug 21 Verified)

| Field | Correct Access | ❌ Common Mistake |
|-------|---------------|-----------------|
| Taxonomy description | `provider['taxonomies'][0]['desc']` | `provider['basic']['taxonomy_description']` (always None) |
| Phone | `addr['telephone_number']` where `addr['address_purpose'] == 'LOCATION'` | `addr['telephone']` or `addr['phone']` |
| City | `addr.get('city')` (from LOCATION address) | `addr.get('address_city')` (key doesn't exist, returns None) |
| City fallback | Check first available address if LOCATION is missing | Filtering on `addr.get('city','')` only (misses valid providers with null city) |

## Cron-Mode NPI Access

- **Use curl via subprocess** — Python `urllib.request.urlopen` fails with "Expecting value: line 1 column 1 (char 0)"
- **URL-encode taxonomies** — `urllib.parse.quote("massage therapist")` → `"massage%20therapist"`
- **Handle ALL CAPS names** — NPI returns `STEPHEN ALBRACHT`; regex must handle via `first.title() if first.isupper()`
- **Rate limit**: 0.3s delay between requests, ~1,000 queries/day per IP
- **Metro filter** — NPI `city=` param is loose; always filter to `{'fresno','clovis','madera','visalia','tulare','hanford'}` in Python
