# Aug 21, 2026 Cycle Results — Fresno Scout Cycle

## Event
Dream Big Fresno — Saturday, August 15, 2026. Joe Morton (COO) speaking.
Cycle run date: Friday, August 21, 2026 (post-event).

## Cycle Execution Summary
- **NPI Registry API:** Fully saturated across all 6 Fresno metro cities. 36 queries tested (6 taxonomies × 6 cities). **1,814 existing providers matched, 0 new leads.**
- **Web discovery sources:** All blocked in cron mode (SearXNG shell-only, DuckDuckGo timeout, directories JS-rendered/empty, Instagram/LinkedIn API blocked).
- **New people inserted:** 0
- **New pipeline links created:** 0

## Verified Database Counts (Aug 21, 2026)

| Metric | Count |
|--------|-------|
| `oliabo_atlanta` pipeline total | **190,857** |
| Fresno metro (6 cities) in `oliabo_atlanta` | **28,540** |
| Fresno | 14,946 |
| Visalia | 4,222 |
| Clovis | 3,582 |
| Madera | 2,004 |
| Hanford | 1,678 |
| Tulare | 1,104 |
| `npi_fresno_metro` source in `people_unified` | **29,102** |
| Unlinked `atlanta_search` Fresno metro leads | **0** |
| CA leads not in `oliabo_atlanta` pipeline | **538,600** (from FEC donors, msv_verified, nashville_search_npi, etc.) |

## NPI Saturation Probe Results — Full 6-City Verification

| City | Taxonomies Tested | Existing | New |
|------|-------------------|----------|-----|
| Fresno | 6 (chiropractor, dietitian, nutritionist, massage therapist, physician, physical therapist) | 742 | 0 |
| Clovis | 6 | 283 | 0 |
| Visalia | 6 | 413 | 0 |
| Madera | 6 | 153 | 0 |
| Tulare | 6 | 65 | 0 |
| Hanford | 6 | 158 | 0 |
| **Total** | **36 queries** | **1,814** | **0** |

## Source Reliability (This Cycle)

| Source | Outcome | Notes |
|--------|---------|-------|
| NPI Registry API | ✅ Working but fully saturated | All providers already in DB across all 6 cities |
| people_unified pipeline queries | ✅ Working | Unix socket for successbrian |
| ecosystem_central agent_reports | ✅ Working | Primary delivery mechanism |
| A2A hub | ✅ Working | Successfully delivered to altair (message_id: 1787303383.802340-oliabo-atlanta-altair) |
| SearXNG | ❌ Blocked | Shell HTML only, no results for Fresno queries |
| DuckDuckGo | ❌ Blocked | Timeout / no results |
| Web directories | ❌ Blocked | JS-rendered, empty, or Tirith-blocked |

## Report Delivery
- `lead_scraper.agent_reports` INSERT: ✅ Success (INSERT 0 1)
- A2A hub `message/send`: ✅ Success — delivered to `altair`

## Conclusion
The Fresno metro pipeline is **fully mature and saturated**. No net-new leads available via automated cron-mode discovery. All NPI providers across Fresno, Clovis, Madera, Visalia, Tulare, and Hanford are already present in `people_unified.people`. All `atlanta_search` Fresno metro leads are already linked to the `oliabo_atlanta` pipeline. All web-based discovery sources remain blocked in cron mode. The viable path forward is enrichment of existing leads rather than new discovery.
