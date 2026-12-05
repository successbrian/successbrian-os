# Nashville Pipeline State — July 12, 2026

Captured from the A2A cycle runner on 2026-07-12T01:33:22Z. Updates the Jul 11 baseline.

## Core Metrics

| Metric | Value | vs Jul 11 |
|--------|-------|-----------|
| **Pipeline Total** | **396,370** contacts (`people.pipelines WHERE pipeline = 'oliabo_nashville'`) | **+8,439 (+2.2%)** |
| **Status Breakdown** | 100% `suspect` (396,370) | Unchanged |
| **Missing City** | 378,038 / 396,370 (95.4%) | Unchanged in raw count |
| **Missing State** | 378,038 / 396,370 (95.4%) | Unchanged in raw count |

**Growth signal:** First non-zero delta after many cycles of stability (~387K for C87-C92). The 8,439 new entries all have the same geography gap as the existing pool (378,038 missing city/state) — suggesting they were imported from a similar NPI or bulk seed source.

## Scoring Snapshot

### Front 5K (rows 0–4999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **null** |
| Total sampled | 5,000 |
| Unscored (NULL) | **5,000 (100%)** |

### Deep 5K (offset 300,000 — rows 300K–304,999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **55.0** |
| Total sampled | 5,000 |
| Unscored (NULL) | **4,792 (95.8%)** |

**Interpretation:** The bulk seed remains almost entirely un-enriched for `lead_score`. Front sample has zero scored rows. Deep sample has 208 scored rows (up from 1 in C92) with avg 55.0 — LIMIT non-determinism in the un-ordered table. No systematic lead_score enrichment has been applied.

## Enrichment Signal (people.people.status)

| Status | Count | % of Pipeline |
|--------|-------|:-------------:|
| verified_msv | 108,210 | 27.3% |
| (null) | 93,062 | 23.5% |
| suspect | 76,894 | 19.4% |
| discovered | 50,821 | 12.8% |
| migrated_clean | 29,360 | 7.4% |
| new | 28,903 | 7.3% |
| enriched | 6,320 | 1.6% |
| no_contact_found | 2,478 | 0.6% |
| bad | 322 | 0.1% |

**Total enriched+verified+migrated:** **143,890 (36.3%)** — consistent with C92.

## Top Source (sample of 1000)

```
msv_verified  →  1000 of 1000 sampled
```

Entirely `msv_verified` — different slice than C92's sample which showed 5 sources. LIMIT non-determinism in the un-ordered 396K table makes source-diversity sampling unreliable cycle-to-cycle. The pipeline likely contains a heterogeneous mix of NPI, msv_verified, tennessean, and other sources.

## Notable Change from Jul 11

| Aspect | Jul 11 | Jul 12 | Change |
|--------|--------|--------|--------|
| Pipeline total | 387,879 | **396,370** | **+8,439** |
| Hub pending | 725 | **1,401** | **+676 (+93%)** |
| Front avg score | 68.3 | **null** | (different LIMIT slice) |
| Deep avg score | 39.0 | **55.0** | (different LIMIT slice) |
| Fleet | 10/10 active | 10/10 active | Stable |
| Hub uptime | 48.4h | 53.9h | +5.5h |

## Fleet & Hub Context

| Metric | Value |
|--------|-------|
| Hub uptime | 53.9 hours (stable) |
| Active agents | 10/10 (5th consecutive cycle) |
| Pending hub messages | 1,401 (+106 from C92, +676 from Jul 11 baseline) |
| Messages for oliabo-nashville | 0 |
| Reports sent | meghan-alpha: sent, altair: sent |

## Upcoming Events (as of Jul 12)

| Event | Dates | Days Out |
|-------|-------|:--------:|
| **🚨 Oasis Expo** | **Jul 18–19** | **6 days** |
| HBCU Wellness | Jul 25 | 13 days |
| Annual Wellness Summit | Jul 27–30 | 16 days |
| Thrive 55+ Ashland | Sep 18 | 68 days |

## Known Names on Hub (stable for 5 cycles)

```
instagram-scraper, mavity-zero, meghan-alpha, oliabo-atlanta,
oliabo-chicago, oliabo-drjerry-zoom, oliabo-edina,
oliabo-nashville, real-estate-lead, watchdog-node-zero
```

## Notes

- **Pipeline growth is the key signal from this cycle.** +8,439 (+2.2%) breaks the extended no-growth pattern. The geography gap remained identical in raw count (378,038), suggesting the new entries also lack city/state data.
- Oasis Expo in **6 days** remains the nearest prospecting opportunity.
- Hub queue continues to grow at ~106/h. Fleet composition stable throughout.
