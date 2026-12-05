# Nashville Pipeline State — Cycle 95 (Jul 12, 2026)

Captured from the A2A cycle runner at ~2026-07-12T12:03Z. Supersedes the Jul 12 01:33 UTC baseline.

## Core Metrics

| Metric | Value | Δ from C93 (Jul 12 01:33) |
|--------|-------|:--------------------------:|
| **Pipeline Total** | **416,006** (`people.pipelines WHERE pipeline = 'oliabo_nashville'`) | **+19,636 (+5.0%)** |
| **Status Breakdown** | 100% `suspect` (416,006) | Unchanged |
| **Missing City** | 378,038 / 416,006 (90.9%) | Same raw count |
| **Missing State** | 378,038 / 416,006 (90.9%) | Same raw count |

**Growth pattern:** This is the **3rd consecutive cycle with growth** (C93: +8,439, C94: +19,594, C95: +19,636). The seeding rate has accelerated from ~8K to ~20K per cycle. All new entries have identical geography gap (378,038 missing city/state has not changed) — confirming they come from a source with no geographic metadata (likely NPI or msv_verified bulk feed).

## Scoring Snapshot

### Front 5K (rows 0–4999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **39.0** |
| Total sampled | 5,000 |
| Scored (non-NULL) | **1 (0.02%)** |

### Deep 5K (offset 300,000 — rows 300K–304,999)

| Metric | Value |
|--------|-------|
| Avg lead_score | **55.0** |
| Total sampled | 5,000 |
| Scored (non-NULL) | **208 (4.2%)** |

**Interpretation:** The bulk seed remains almost entirely un-enriched for `lead_score`. The deep sample's 208 scored rows (avg 55.0) are a tiny fraction. No systematic lead_score enrichment has been applied to this pipeline.

## Enrichment Signal (people.people.status) — LIMIT 100K Sample

⚠️ **LIMIT sampling note:** This is a 100K-sample estimate, not a full-pipeline query. The C93 full-pipeline query showed 108,210 verified_msv (27.3%), while this 100K LIMIT sample shows only 11,347. See `references/enrichment-sampling-variance.md` for the sampling bias analysis.

| Status | Count (100K sample) | % of Sample | Estimated Absolute (extrapolated) | Δ from C93 Absolute |
|--------|:-------------------:|:-----------:|:--------------------------------:|:-------------------:|
| suspect | 48,936 | 48.9% | ~203,542 | +126,648 |
| new | 20,591 | 20.6% | ~85,655 | +56,752 |
| verified_msv | 11,347 | 11.3% | ~47,199 | -61,011* |
| discovered | 8,921 | 8.9% | ~37,104 | Same source |
| (null) | 7,217 | 7.2% | ~30,017 | -63,045* |
| enriched | 2,033 | 2.0% | ~8,456 | +2,136 |
| no_contact_found | 877 | 0.9% | ~3,648 | +1,170 |
| bad | 78 | 0.1% | ~324 | +2 |

*\*The verified_msv and (null) drops are LIMIT sampling artifacts, not real regressions. See enrichment-sampling-variance.md.*

## Top Source (sample of 1000)

```
npi_drjerryzoom → 1000 of 1000 sampled
```

Entirely `npi_drjerryzoom` — confirming the NPI crawl source continues to dominate the physical beginning of the table.

## Notable Changes from C93

| Aspect | C93 | C95 | Change |
|--------|:---:|:---:|:------:|
| Pipeline total | 396,370 | **416,006** | **+19,636 (+5.0%)** |
| Hub pending | 1,401 | 1,499 | +98 (+7%) |
| Front avg score | null | 39.0 | LIMIT variance |
| Deep avg score | 55.0 | 55.0 | Unchanged |
| Fleet | 10/10 active | 10/10 active | Stable (13th consecutive) |
| Hub uptime | 53.9h | 65.4h | +11.5h (record) |

## Fleet & Hub Context

| Metric | Value |
|--------|-------|
| Hub uptime | 65.4 hours (new record) |
| Active agents | 10/10 (13th consecutive cycle at equilibrium) |
| Pending hub messages | **1,499** (frozen at ~2/h overnight rate) |
| Messages for oliabo-nashville | 0 |
| Variants claimed | 0 |
| Reports sent | meghan-alpha: ✅ sent |

## Upcoming Events (as of C95)

| Event | Dates | Days Out | Priority |
|-------|:-----:|:--------:|:--------:|
| **🚨 Oasis Expo #1** | **Jul 18-19** | **6d** | 🔴 2 events same day |
| **🚨 Fibroid Awareness** | **Jul 18, 9AM** | **6d** | Edgehill, free |
| Oasis Expo #2 | Jul 25-26 | 13d | |
| HBCU Wellness | Jul 25 | 13d | Gallatin |
| **Annual Wellness Summit** | **Jul 28-30** | **16d** | Grand Hyatt |
| Oasis Expo #3 | Aug 15-16 | 34d | |
| Oasis Expo #4 | Aug 22-23 | 41d | |
| Oasis Expo #5 | Aug 29-30 | 48d | |
| Next Health Longevity | Sep 12 | 62d | |
| Oasis Expo #6 | Sep 12-13 | 62d | |
| Thrive 55+ Ashland City | Sep 18 | 68d | |
| First Resp Wellness | Oct 5-6 | 85d | |

**🔴 Dual-scope day (Jul 18):** Oasis Expo #1 (weekend hours, Tanger Outlets) + Fibroid Awareness (9AM, Edgehill). Two events on the same day — high-density prospecting window.

## Summary

- **Pipeline growth accelerating:** +19,636 per cycle — ongoing bulk seeding confirmed. 416K total.
- **Enrichment diluted by sample bias:** LIMIT 100K underrepresents verified_msv by ~90% vs C93 full query. Not a real regression.
- **6 days to nearest event:** Dual-scope day Jul 18 — highest priority this cycle.
- **Fleet stable:** 10/10 active for 13th consecutive cycle. No new events discovered (search degraded at this hour).
