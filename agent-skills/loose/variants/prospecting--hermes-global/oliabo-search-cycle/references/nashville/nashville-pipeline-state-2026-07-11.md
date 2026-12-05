# Nashville Pipeline State — July 11, 2026

Captured from the A2A cycle runner on 2026-07-11T20:04:14Z. Baseline for cycle-over-cycle pipeline evolution tracking.

## Core Metrics

| Metric | Value |
|--------|-------|
| **Pipeline Total** | **387,879** contacts (`people.pipelines WHERE pipeline = 'oliabo_nashville'`) |
| **Status Breakdown** | 100% `suspect` (387,879) |
| **Missing City** | 378,038 / 387,879 (97.5%) |
| **Missing State** | 378,038 / 387,879 (97.5%) |

## Scoring Snapshot

Two 5,000-row samples were taken to assess lead_score coverage:

### Front 5K (rows 0–4999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **68.3** |
| Total sampled | 5,000 |
| Unscored (NULL) | **4,997** (99.9%) |

### Deep 5K (offset 300,000 — rows 300K–304,999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **39.0** |
| Total sampled | 5,000 |
| Unscored (NULL) | **4,999** (99.98%) |

**Interpretation:** The bulk seed loaded without computing `lead_score`. Only 3–1 out of 5,000 have scores in each sample. The "avg" is essentially meaningless — it's the average of those 3–1 scored rows. Vera enrichment has not reached this pipeline yet.

## Top Source

The `source_sample` (LIMIT 1000) returned only one source:

```
npi_nashville_Physician Assistant, Medical  →  1000 of 1000 sampled
```

This suggests the pipeline was seeded from the NPI (National Provider Identifier) database filtered to Nashville-based Physician Assistants and Medical professionals. All 1,000 sampled rows have the same source, implying the remaining ~386K likely share it too.

## Fleet & Hub Context

| Metric | Value |
|--------|-------|
| Hub uptime | 48.4 hours (stable) |
| Active agents | 10/10 |
| Pending hub messages | 725 |
| Messages for oliabo-nashville | 0 |
| Reports sent | meghan-alpha: sent, altair: sent |

## Upcoming Events (as of Jul 11)

| Event | Dates | Days Out |
|-------|-------|:--------:|
| Oasis Expo | Jul 18–19 | 7 days |
| HBCU Wellness | Jul 25 | 14 days |
| **Annual Wellness Summit** 🎯 | **Jul 27–30** | 16 days |
| Thrive 55+ Ashland | Sep 18 | 69 days |

## Known Names on Hub

```
instagram-scraper, mavity-zero, meghan-alpha, oliabo-atlanta,
oliabo-chicago, oliabo-drjerry-zoom, oliabo-edina,
oliabo-nashville, real-estate-lead, watchdog-node-zero
```

**Notable absence:** `altair` is not registered on this hub instance. Despite this, `message/send` returned `sent: true` (per Pitfall #16 edge case — `sent: true` does not confirm delivery to an unregistered agent).

## Notes

- The pipeline is massive (387K) but almost entirely un-enriched. No lead scores, no geography, no status beyond `suspect`.
- Before any geo-targeted outreach can begin, city/state enrichment is required for ~378K contacts.
- The Annual Wellness Summit (Jul 27-30) remains the flagship event — 16 days out. No MLM/direct-selling presence detected at this event per the speaker/sponsor audit.
