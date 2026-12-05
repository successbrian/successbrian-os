# Aug 18, 2026 — Fresno ATL Search Cycle Report

## Cycle Summary
- **Agent:** oliabo-atlanta
- **Event:** Dream Big Fresno (Aug 15, 2026)
- **Cycle type:** atlanta_search_cycle_fresno
- **New leads inserted:** 0
- **Status:** Complete — pipeline mature, no net-new discovery

## Pipeline Counts (people_unified)
| Metric | Count |
|--------|-------|
| Total oliabo_atlanta pipeline | 57,249 |
| CA-only | 57,249 |
| Fresno metro (6 cities) | 45,522 |
| High-score prospects (≥50) | 7,971 |
| Leads with email | 2,107 |
| atlanta_search source (Fresno metro) | ~32,598 |

City breakdown:
- Fresno: 14,559 | Visalia: 7,936 | Clovis: 6,768 | Madera: 4,274 | Hanford: 3,506 | Tulare: 2,479

## Discovery Results

### NPI Registry API Spot-Check
- **Queried:** 1,168 providers (8 taxonomies × 6 cities)
- **New leads found:** 0
- **Duplicate rate:** 100%
- **Existing NPIs loaded:** 3,233 from `atlanta_search` + `npi_fresno_metro`
- **Conclusion:** Fully saturated — every provider already in pipeline

**NPI field mapping verified:** `provider.get('number')` returns the NPI. `provider.get('basic', {}).get('npi')` returns `None`. Use `basic.first_name` + `basic.last_name` for names.

### SearXNG Discovery
- **Queries executed:** 10
- **Unique URLs collected:** 713
- **URLs with emails:** 6
- **Actionable leads:** 0
- **Email quality:** All junk
- **Conclusion:** No reliable contact data from SearXNG for Fresno

### Supplementary Sources
All blocked/unreliable per maturity skill

## A2A Delivery
- **A2A hub:** Unreachable — all endpoints return SearXNG HTML
- **agent_reports:** Delivered successfully

## Next Steps
1. Pivot to enrichment for 7,971 high-score prospects
2. Pivot to outreach for 2,107 leads with emails
3. Do not attempt further discovery until new source becomes available
