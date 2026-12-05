# Chicago Pipeline State — 2026-07-12 (Cycle 96, 22:32 UTC)

## A2A Hub Telemetry

| Metric | Value |
|--------|-------|
| Fleet | 12 known, 11 active |
| Uptime | **9,248s (2.6h)** — post-restart stability confirmed |
| Pending queue | 2,110 (growing ~118/h) |
| Messages for chi-scout | 0 meaningful |
| oliabo-chicago status | active |
| Oliabo fleet variants | 5 (oliabo-atlanta, oliabo-chicago, oliabo-drjerry-zoom, oliabo-edina, oliabo-nashville) |
| Near-miss variants | 0 |
| Report sent to | meghan-alpha ✅ (29th consecutive delivery) |

## Hub Restart Context

- Hub restarted between ~03:05 UTC and ~20:30 UTC on Jul 12 (uptime dropped from 199,387s/55.4h at Cy93 to 1,957s at Cy94)
- Now at 2.6h stable uptime — fully recovered
- No re-registration needed (Scenario A — oliabo-chicago survived restart as active)

## Pipeline Summary

| Metric | Value | Source | Notes |
|--------|-------|--------|-------|
| pipelines count | **360,317** | people_unified.people.pipelines WHERE pipeline='oliabo_chicago' | +17,240 vs Cy94 (343,077) — NPI batch seeding |
| sent emails | **68,629** | people.email_tracking × pipelines join | ~19% email coverage |
| scraper total | **11,092** | ecosystem_central.lead_scraper.oliabo_leads WHERE city ILIKE 'chicago%' | Stable |
| source diversity | **225** | ecosystem_central | Stable |
| events in DB | **0** | people.events WHERE pipeline='oliabo_chicago' | ⚠️ GAP persists — no events inserted despite rich external calendar |
| enrichment signal | **7,531 meaningful / 100K sample (7.5%)** | people.people status breakdown | Sample-based query |

## Enrichment Signal Detail (100K sample)

| Status | Count |
|--------|-------|
| Meaningful (enriched/verified/migrated/discovered) | 7,531 (7.5%) |
| Sample total | 100,000 |

## Events

### Web Search Results (22:32 UTC)

| Query | Result |
|-------|--------|
| Chicago wellness expo health fair Jul/Aug 2026 | **Variant B** — Indiana Black Expo, Russian expo pages (irrelevant) |
| "Oliabo" Chicago event 2026 | **Variant B** — Oliabo.com (virtual-only), Chicago general events |
| "Black Women's Expo" Chicago 2026 | ✅ **CONFIRMED** — Ticketfalcon (Jul 31–Aug 2, McCormick Place, active). Also hellotravel.com, ABC7 reference. |

**Net new events discovered: 0**

### Confirmed Event Calendar (unchanged)

| Event | Date | Venue | Status |
|-------|------|-------|--------|
| Faces of Fitness Chicago | Jul 25-26 | Chicago | SOLD OUT |
| NAWBO Summer Social | Jul 29, 4-6 PM | BMO Tower, 320 S Canal St | ✅ CONFIRMED |
| BWe NEXT Black Women's Expo 🥇 | Jul 31–Aug 2 | McCormick Place | ✅ TRIPLE-CONFIRMED |
| Community Wellness Fair | Aug 1 | Student Center East Tower | ✅ CONFIRMED |
| Health & Wellness Back to School Fest | Aug 1 | 7358 S Cottage Grove Ave | ✅ CONFIRMED |
| Ghost Donkey Wellness Pitch + Mixer | Aug 3 | Ghost Donkey / 415 N Dearborn | ✅ BOTH CONFIRMED |
| Chicago Summer Style & Wellness Fest | Aug 14 | Rosemont Convention Center | ✅ CONFIRMED |
| 100 Black Men Health & Wellness Expo | Aug 26, 10-2 | Chicago State University | ✅ CONFIRMED |

## Observations

- **Pipeline growth acceleration**: 360,317 (+17,240 in ~2h) — NPI batch seeding is actively populating people.pipelines. This is the fastest growth observed in recent cycles.
- **Events DB gap persists**: 0 events in people.events for this pipeline despite 9+ confirmed external events. This is a structural data-population gap — events are tracked in chicago-events.md but never inserted into the DB table.
- **Web search degradation continues**: Only 1 of 3 queries succeeded (BWe). General wellness queries and Oliabo-specific queries consistently return irrelevant results (Variant B/C).
- **No Oliabo-specific Chicago event**: Oliabo.com/launch remains virtual-only with no Chicago in-person event.

## Cycle Summary

`CHICAGO CYCLE|pipe=360317|scraper=11092|sent=68629|ev_db=0|gap=True|msgs=0|fleet=11/12|pending=2110|uptime=9248s`
