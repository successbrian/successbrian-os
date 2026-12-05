# Aug 20, 2026 — Fresno Search Cycle Execution Notes

## Cycle Goal
Run Oliabo Atlanta search cycle for Fresno metro (Aug 15, 2026 event). Insert new prospects into `people_unified.people` with `source='atlanta_search'`, `pipeline='oliabo_atlanta'`.

## Database Access Fix
- `people_unified` is a **separate database**, not a schema in `ecosystem_central`
- `memory_writer` role has **NO access** to `people_unified.people` — returns `permission denied for schema people`
- Only `successbrian` can query/insert `people_unified` tables
- Reporting still goes to `ecosystem_central.lead_scraper.agent_reports` via `memory_writer`

## NPI Spot-Check Results
- **3 cities × 2 taxonomies** (fresno/clovis/visalia × chiropractor/nutritionist)
- **124 fetched**, **124 existing** → **100% duplicate rate**
- **0 net-new** after cross-source dedup
- `atlanta_search` source confirmed **fully saturated**

## Cross-Source Dedup Critical
Initial spot-check without cross-source verification returned 0 existing (false "new" leads). When checked across ALL CA sources (`atlanta_search`, `nashville_search`, `npi_fresno_metro`, `npi_atlanta`, `chicago_search`), all 124 were existing records under `nashville_search`.

## Direct Site Discovery
- DuckDuckGo HTML search: returned shell page, no result links
- Business directory curl attempts: no usable contact data
- **0 new leads** from alternative web sources

## Pipeline State (Verified)
| City | Count |
|------|-------|
| Fresno | 84,270 |
| Visalia | 25,181 |
| Clovis | 17,740 |
| Madera | 14,462 |
| Hanford | 10,236 |
| Tulare | 7,118 |
| **Total** | **159,992** |

All CA-only. `atlanta_search` holds 28,513 of those; 4,802 have `primary_email`.

## Recommendation
Both NPI and web discovery are saturated/blocked. Pivot to enrichment of existing pipeline leads.
