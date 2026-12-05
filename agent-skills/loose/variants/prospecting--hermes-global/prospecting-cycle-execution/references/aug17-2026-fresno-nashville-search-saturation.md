# Aug 17, 2026 — Nashville Search Cycle Fresno Metro Saturation

## Session Summary
Cron-mode execution of the Nashville search cycle for Fresno metro territory (Dream Big Fresno, Aug 15, 2026).

## Key Finding: Source Fully Saturated

The `nashville_search` source is **fully saturated** for Fresno metro. No new prospects can be discovered via this source.

### NPI Discovery Results
- **14 wellness taxonomies** tested: acupuncturist, psychologist, social worker, nurse practitioner, occupational therapist, midwife, pharmacist, optometrist, chiropractor, dietitian, nutritionist, massage therapist, physician, physical therapist
- **6 cities** tested: Fresno, Clovis, Madera, Visalia, Tulare, Hanford
- **Total providers fetched:** 8,737
- **New after dedup:** 0
- **Existing in DB:** 8,737 (100% dedup rate)

### Sample Verified Duplicates
Every sampled "new" lead already existed in `people_unified` under `nashville_search` or related sources:
- THAN AW — 3 existing `nashville_search` records
- TYLER BRAZ — 3 existing records (`nashville_search_npi`, `wellness_fresno`, `atlanta_search`)
- GEORGINA CASTLE — 3 existing `nashville_search` records
- VICTOR CHAVEZ — existing `nashville_search` + FEC donor records
- CAROL COATNEY — existing `nashville_search` + `npi_fresno_chicago`
- All 10 sampled names had multiple existing records

### Web Search Results
- **SearXNG:** Blocked/degraded in cron mode (raw IP + HTTP blocked by Tirith)
- **DuckDuckGo/Google:** Returned only generic tourism/national content for Fresno wellness/MLM queries
- **Usable person-level leads:** 0

## Database State
| Metric | Count |
|--------|-------|
| `nashville_search` total | 107,779 |
| `nashville_search` in Fresno metro | 97,649 |
| `oliabo_nashville` pipeline | 124,914 |

## Recommendation
Future cycles should:
1. Pivot to enrichment of existing 97,649 Fresno metro leads
2. Target a new territory where the source is not saturated
3. Do not re-run identical NPI queries for Fresno metro
