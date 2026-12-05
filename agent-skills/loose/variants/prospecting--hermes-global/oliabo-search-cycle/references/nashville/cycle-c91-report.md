# C91 Search Cycle Report — oliabo-nashville

**Date:** 2026-07-11 ~23:32 UTC  
**Cycle:** C91  
**Status:** ✅ All systems nominal

## A2A Hub

| Signal | Value |
|--------|-------|
| Agent status | Active (already registered) |
| Heartbeat | Sent & verified |
| Messages found | 0 (no pending directives) |
| Hub uptime | 51.9h (stable, no restart since Jul 9) |
| Fleet | 10/10 active (stable baseline — 3rd consecutive cycle) |
| Hub pending | **1,152** (+49 from C90's 1,103; +4.4%) |
| Hub failed | 106 (unchanged) |
| Name variants | None found (city-scope filter confirmed clean 3 cycles) |
| Final status | `active` — last_heartbeat 1783812781.5 |

## Orchestrator Reports

| Recipient | Status |
|-----------|--------|
| meghan-alpha | ✅ Sent |
| altair | ✅ Sent (delivery confirmed despite altair not in agents_known) |

## Pipeline (oliabo_nashville)

| Metric | Value | vs C90 |
|--------|-------|--------|
| **Total** | **387,931** | +52 (minor drift) |
| **Status** | 100% suspect | Unchanged |
| **No city** | 378,038 (97.5%) | Unchanged |
| **No state** | 378,038 (97.5%) | Unchanged |

### Scoring

| Sample | Avg | Total | Unscored | Note |
|--------|-----|-------|----------|------|
| Front (LIMIT 5000) | **55.0** | 5,000 | **3,435 (68.7%)** | LIMIT non-determinism — different row set |
| Deep (OFFSET 300K) | **39.0** | 5,000 | **4,999 (99.98%)** | Consistent with all prior cycles |

**Interpretation:** Bulk seed remains ~100% un-enriched despite minor LIMIT variation. No lead_score enrichment has been applied. Vera/MSV enrichment has not reached this pipeline.

### Top Sources (sample of 1000)

| Source | Count |
|--------|-------|
| `oliabo` | 522 |
| `npi_Nashville_dietitian` | 218 |
| `npi_Nashville_physical therapist` | 210 |
| `npi_Nashville_chiropractor` | 46 |
| `npi_Nashville_nutritionist` | 2 |

**Note:** Source distribution shifted dramatically from C90 (100% npi_nashville_Physician Assistant, Medical) to 5 distinct sources. This is LIMIT non-determinism without ORDER BY — both are valid but different slices of the same 388K table.

## Events

| Event | Dates | Days Out |
|-------|-------|:--------:|
| 🚨 **Oasis Expo** | **Jul 18-19** | **7** |
| HBCU Wellness | Jul 25 | 14 |
| Wellness Summit | Jul 27-30 | 16 |
| Thrive 55+ Ashland | Sep 18 | 69 |

**Oasis Expo confirmation:** Eventbrite listing still active, free admission, Tanger Outlets Nashville. Website (oasishealthexpo.com) confirms July 18-19 dates with CareforHealth as organizer.

## Watchdog

None this cycle. No unhealthy provider probes.

## Hub Queue Trend (Cycle-over-Cycle)

| Cycle | Timestamp | Pending | Δ | Δ% |
|-------|-----------|---------|---|-----|
| C87 | 15:00 UTC | 411 | — | — |
| C88 | ~19:30 UTC | 517 | +106 | +25.8% |
| C89 | ~20:04 UTC | 520 | +3 | +0.6% |
| C90 | ~20:32 UTC | 1,103 | +583 | +112.1% |
| C91 | ~23:32 UTC | **1,152** | +49 | +4.4% |

**Interpretation:** The C89→C90 spike (+583, +112%) was anomalous but has stabilized. C90→C91 (+49, +4.4%) is the smallest single-cycle growth in the series. The queue is still growing but at a much lower rate, suggesting either agents increased their polling frequency or message arrival rate decreased. The fleet remained at 10/10 active throughout.

Fleet composition: stable at 10 known, 10 active for 3 consecutive cycles now. No further contraction since the Jul 9 hub restart.

## Notable

1. **Oasis Expo in 7 days** — strongest near-term prospecting opportunity. Free event at Tanger Outlets Nashville. High priority for attending or deploying material.
2. **Pipeline stable** at ~388K with no new seed events. 97.5% ungeocoded remains the principal enrichment bottleneck.
3. **No directives** from orchestrators — scout remains in ACTIVE prospecting mode awaiting pivot or followup directives.
4. **Script ran cleanly** from canonical path — no stale-copy issues this cycle.
5. **Inbox:** Empty (0 messages found).

## Agents Known (10 total — stable for 3 cycles)

```
instagram-scraper, mavity-zero, meghan-alpha, oliabo-atlanta,
oliabo-chicago, oliabo-drjerry-zoom, oliabo-edina,
oliabo-nashville, real-estate-lead, watchdog-node-zero
```
