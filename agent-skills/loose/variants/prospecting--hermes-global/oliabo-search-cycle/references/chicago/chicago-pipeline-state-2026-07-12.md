# Chicago Pipeline State — 2026-07-12 (Cycle 96)

## Full Pipeline Audit (Jul 12, 04:06 UTC)

### Scraper Inventory — `ecosystem_central.lead_scraper.oliabo_leads`

| Metric | Value | Notes |
|--------|-------|-------|
| Total leads | 4,783 | Stable plateau since late June |
| With phone | 4,630 (97%) | NPI suburb crawl |
| With email | 102 | Ceiling — no new emails since Cycle 66 |

### Send-Engine — `people_unified.people.pipelines`

| Metric | Value | Notes |
|--------|-------|-------|
| Pipeline entries | **360,305** | ↑ +17,228 from Jul 7 (343K). Growth from NPI bulk-load or Vera enrichment. |
| Email coverage | Timed out at 45s | 360K pipeline too large for fast JOIN with people.emails |
| Lead scores | Not computed | Bulk seed — expected |
| Email sent to date | 58,572 | 18 days past Jun 24 Joe Morton event |
| Events registered | **0** | 🚨 No upcoming events in `people.events` for this pipeline |

### Enrichment Signal — `people.people.status`

| Status | Count | Meaning |
|--------|-------|---------|
| *(empty)* | 211,442 | No status — bulk-seeded, untouched |
| suspect | 122,318 | Default campaign lifecycle |
| **enriched** | **19,021** | ✅ Vera enrichment completed |
| new | 3,310 | Fresh pipeline entries |
| **migrated_clean** | **2,249** | ✅ Cleaned records |
| no_contact_found | 1,285 | Holehe/maigret: nothing found |
| discovered | 582 | Raw leads |
| bad | 56 | Invalid contacts |
| hallucinated | 36 | AI-hallucinated enrichment |
| verified_msv | 6 | Multisource-verified |

**Meaningfully enriched:** 21,276 (5.9%) — enriched + migrated_clean + verified_msv.
**Unenriched:** ~337K (empty + suspect + new).

### Score Distribution

No scores — bulk seed without `lead_score`. Expected.

## New Venues Discovered (Cycle 96)

| Event | Date | Venue | Priority |
|-------|------|-------|----------|
| Faces of Fitness Chicago | Jul 25-26 | Chicago outdoor | Medium — sold out |
| Community Wellness Fair | Aug 1 | Student Center East, Chicago | Low |
| **Veggie Fest Chicago** | **Aug 8-9** | **Danada South Park, Lisle** | **HIGH — 40K attendees** |

## Pipeline Growth Trend

| Date | Pipeline | Delta | Source |
|------|----------|-------|--------|
| Jul 7 | 343,077 | — | Campaign management skill baseline |
| Jul 12 | **360,305** | **+17,228 (+5%)** | Cycle 96 full pipeline audit |

Growth attributable to NPI bulk-load or pipeline seeding from `people.people` by geography.

## Event Gap

`people.events` returned **0 rows** for `oliabo_chicago` pipeline. 360K pipeline contacts and 58K sent emails without a registered campaign target — the Jun 24 Joe Morton event is 18 days past. Veggie Fest Chicago (Aug 8-9) would be the logical next campaign target.
