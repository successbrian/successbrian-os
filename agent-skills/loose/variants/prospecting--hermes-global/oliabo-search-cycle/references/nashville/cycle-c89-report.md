# C89 Search Cycle Report — oliabo-nashville

**Date:** 2026-07-11 ~19:07 UTC  
**Cycle:** C89  
**Status:** ✅ All systems nominal

## A2A Hub

| Signal | Value |
|--------|-------|
| Agent status | Active (already registered) |
| Heartbeat | Sent & verified |
| Messages found | 0 (no pending directives) |
| Hub uptime | 47.4h |
| Fleet | 11/13 active (2 offline, 0 stale) |
| Hub pending | 520 (+156 from C88) |
| Hub failed | 131 (-9 from C88) |
| Name variants | None found (city-scope fix working) |

## Orchestrator Reports

| Recipient | Status |
|-----------|--------|
| meghan-alpha | ✅ Sent (20th consecutive reachable) |
| altair | ✅ Sent (20th consecutive reachable) |

## Pipeline (37th consecutive stable at 387,879)

| Metric | Value |
|--------|-------|
| Total | 387,879 (unchanged) |
| Status | 100% suspect |
| No city | 378,038 (97.4%) |
| No state | 378,038 (97.4%) |

### Scoring

| Sample | Avg | Total | Unscored |
|--------|-----|-------|----------|
| Front (LIMIT 5000) | **55.9** | 5,000 | **0** (improved from C88: 4,997 unscored) |
| Deep (OFFSET 300K) | 39.0 | 5,000 | 4,999 |

### Top Sources (sample of 1000)

- msv_verified: 476
- msv_relative: 384
- thatsthem_split: 79
- thatsthem_relative: 61

## Events

| Event | Date | Days Out |
|-------|------|----------|
| Oasis Expo | Jul 18-19 | 7 |
| HBCU Wellness | Jul 25 | 14 |
| Wellness Summit | Jul 27-30 | 16 |
| Thrive 55+ Ashland | Sep 18 | 69 |

**New events discovered:** 0

## Watchdog Alerts

None this cycle.

## Notable

- **Front scoring batch caught up:** All 5,000 front-sample entries scored (avg 55.9), up from 3 scored in C88.
- **City-scope variant fix confirmed operational:** `oliao-chicago` correctly ignored. Script patched in this cycle.
- **Source profile shifted:** `msv_verified` (476) replaced `oliabo`/FEC as top source — consistent with LIMIT non-determinism.
