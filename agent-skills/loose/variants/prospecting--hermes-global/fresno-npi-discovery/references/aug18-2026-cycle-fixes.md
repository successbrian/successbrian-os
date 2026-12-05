# Aug 18, 2026 Cycle — Atlanta Source, Fresno Metro

## Verified Result
- **0 net-new leads** inserted into `people_unified.people`
- **9 NPI spot-check queries** executed (3 cities × 3 taxonomies)
- **299 existing providers** found, **0 net-new**
- **2 apparent new leads** initially detected, but both existed under `npi_fresno_metro` source after cross-source check

## Session Findings

### Saturation Confirmed (Atlanta Source)
Multiple verification cycles (Aug 17–18) confirm `atlanta_search` is fully saturated for Fresno metro. No new NPI providers are available under this source tag.

### Cross-Source Existence Check Pitfall
The initial spot-check used a single-source existence query (`p.source = 'atlanta_search'`) which produced 2 false positives. When re-checked against ALL sources (`atlanta_search`, `npi_fresno_metro`, `nashville_search`), both leads were found existing under `npi_fresno_metro`.

**Lesson:** Always use cross-source dedup when verifying NPI spot-checks. The `npi_fresno_metro` source contains 27,129+ leads from prior cycles and will match most "new" NPI providers.

### Loose City Filter Examples
The NPI API `city=` parameter returned providers from:
- **Within metro:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford, Reedley
- **Out-of-area:** Prather, Stanford, Santa Ana, San Jose, Sacramento, Tarrytown, Santa Barbara, Salinas, Palo Alto, Modesto, Omaha, Wasilla

Python-side filtering to `METRO_SET` is mandatory.

### Pipeline State (Aug 18, 2026)
- **Total `oliabo_atlanta` pipeline:** 57,249
- **Fresno metro in pipeline:** 56,264
- **`atlanta_search` source in Fresno metro:** 23,690
- **Unlinked `atlanta_search` records:** 0
- **High-score prospects (≥50):** 3,145
- **Leads with email:** 26,438

### City Breakdown ( oliabo_atlanta pipeline )
| City | Count |
|------|-------|
| Fresno | 29,452 |
| Visalia | 8,624 |
| Clovis | 7,170 |
| Madera | 4,588 |
| Hanford | 3,809 |
| Tulare | 2,621 |

### Cron-Mode Delivery
- A2A hub: blocked (SearXNG shell returned)
- `lead_scraper.agent_reports` via `memory_writer`: working ✅
- Report timestamp: 2026-08-19 04:08:24

## Script
`/tmp/fresno-search-cycle.py` — Full cycle script with metro filtering, cross-source dedup, and staging-table insert.
