# Chicago Pipeline State — 2026-07-12 (Cycle, ~06:30 UTC)

## Send-Engine Source: `people_unified.people.pipelines`

| Metric | Value | Notes |
|--------|-------|-------|
| Pipeline entries | **360,317** | Stable (unchanged) |
| Emails sent | **60,980** | (prior snapshot figure) |
| Future events in DB | **0** | Event gap persistent — no campaign target registered |
| Scraper → Pipeline gap | **351,376** | Bulk-seeded pipeline vs. scout-discovered leads |

## Canonical Source: `ecosystem_central.lead_scraper.oliabo_leads`

| Metric | Value | Notes |
|--------|-------|-------|
| Total leads | **8,941** | +1,650 from prior snapshot — suburb crawl |
| Source diversity | **72** distinct sources | Healthy multi-source pipeline |
| Status breakdown | 7,086 new / 205 pending | Vast majority ready for enrichment |

## Enrichment Signal (100K sample, ~28% of pipeline)

| Status | Count | % of Sample | Notes |
|--------|-------|-------------|-------|
| suspect | 49,811 | 49.8% | Campaign status, NOT data maturity |
| null (untouched) | 38,723 | 38.7% | Never touched by Vera/MSV |
| enriched | **7,908** | **7.9%** | Full Vera/MSV enrichment done |
| new | 2,728 | 2.7% | Recently enriched, awaiting classification |
| no_contact_found | 769 | 0.8% | Enrichment attempted, no email found |
| hallucinated | 35 | 0.0% | Flagged as AI hallucination |
| bad | 26 | 0.0% | Invalid data |
| **Total meaningful** | **~11,405** | **~11.4%** | enriched + new + no_contact_found |

## A2A Hub Telemetry

| Metric | Value |
|--------|-------|
| Fleet | 10/10 active |
| Uptime | **221,322s (61.5h) — new record** |
| Pending queue | 1,502 (overnight freeze) |
| Messages for chi-scout | 0 |
| Report sent to | meghan-alpha (altair, oliabo-lead not on hub) |

## New Discovery This Cycle — NPI Suburb Crawl (20 suburbs × 13 taxonomies)

| Metric | Value |
|--------|-------|
| API calls | 260 |
| Providers found | 13,699 |
| Unique names | 12,604 |
| Existing in DB | 11,019 |
| New to people.people | **1,652** |
| New to scraper table | **1,650** |

Target suburbs: Schaumburg, Naperville, Arlington Heights, Evanston, Oak Park, Skokie, Des Plaines, Mount Prospect, Hoffman Estates, Wheaton, Glenview, Park Ridge, Downers Grove, Crystal Lake, Algonquin, Huntley, Barrington, Lake Zurich, Deerfield, Highland Park

Taxonomies: chiropractor, nutritionist, dietitian, acupuncturist, massage therapist, physical therapist, nurse practitioner, registered nurse, psychologist, social worker, midwife, optometrist, dentist

## Confirmed Events (from prior cycles — 8 events, 0 in DB)

| Event | Date | Venue | Days Out |
|-------|------|-------|----------|
| Faces of Fitness Chicago | Jul 25-26 | Chicago | 13 |
| NAWBO Summer Social | Jul 29 | BMO Tower | 17 |
| BWe Next | Jul 31-Aug 2 | McCormick Place | 19 |
| Community Wellness Fair | Aug 1 | Student Center East | 20 |
| Veggie Fest Chicago | Aug 8-9 | Lisle, IL | 27 |
| Life Time Chicago Half Pre-Race | Sep 25-26 | Navy Pier | 75 |
| SCW Midwest MANIA | Oct 2-4 | Rosemont | 82 |
| Abbott Health & Fitness Expo | Oct 8-10 | McCormick Place | 88 |
| Chicago Women's Expo | Oct 24-25 | Rosemont | 104 |

## Cross-Cycle Trend

- Pipeline stable at ~360K since Jul 7 bulk seed
- Scraper growing steadily: 1,092 to 4,783 to 7,291 to **8,941**
- Enrichment: ~11.4% meaningful (stable cycling)
- Event gap: unchanged across ALL cycles — zero future Chicago events ever registered
