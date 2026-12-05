# Aug 21, 2026 — Fresno Search Cycle Execution Notes

## Cycle Goal
Run Oliabo Nashville search cycle for Fresno metro (Dream Big Fresno, Aug 15, 2026). Verify saturation and attempt net-new discovery via NPI Registry API.

## NPI Spot-Check Results
- **3 cities × 3 taxonomies** (fresno/clovis/visalia × chiropractor/nutritionist/massage therapist)
- **302 fetched**, **302 existing** → **100% duplicate rate**
- **0 net-new** after cross-source dedup
- `nashville_search` source confirmed **fully saturated** as of Aug 21

## City Field Bug Fixed
During this cycle, discovered that `addr.get("address_city")` returns `None` for all NPI v2.1 LOCATION addresses. The correct key is `addr.get("city")`. Verified against live NPI response:
```json
{
  "address_purpose": "LOCATION",
  "city": "FRESNO",
  "address_1": "1300 E SHAW AVE STE 155",
  "telephone_number": "559-225-4945"
}
```
Patched `fresno-npi-discovery` skill to correct this field name and update the fallback documentation.

## Pipeline State (Verified)
| Metric | Value |
|--------|-------|
| oliabo_nashville pipeline total | 293,715 |
| Fresno metro top cities | Fresno: 152,307 / Visalia: 31,728 / Clovis: 24,098 / Madera: 18,580 / Hanford: 11,575 / Tulare: 8,280 |
| Unlinked NPI leads (npi_fresno_metro + npi_fresno_discovery) | 2,068 |
| Net-new prospects this cycle | 0 |

## Recommendation
Both NPI and web discovery remain saturated/blocked. Pivot to enrichment of existing pipeline leads or link the 2,068 unlinked NPI records.
