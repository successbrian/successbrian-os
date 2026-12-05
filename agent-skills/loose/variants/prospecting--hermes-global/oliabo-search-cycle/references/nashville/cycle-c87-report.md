# C87 Search Cycle Report — oliabo-nashville

**Date:** 2026-07-11 ~17:05 UTC  
**Cycle:** C87  
**Status:** ✅ All systems nominal

## A2A Hub

| Signal | Value |
|--------|-------|
| Agent status | Active (already registered) |
| Heartbeat | Sent & verified |
| Messages found | 0 (no pending directives) |
| Hub uptime | 45.4h |
| Fleet | 10/10 active |
| Hub pending | 314 (+7 from C86) |
| Hub failed | 137 (+7 from C86) |
| Name variants | None found |

## Orchestrator Reports

| Recipient | Status | Note |
|-----------|--------|------|
| meghan-alpha | ✅ Sent (first attempt) | Active on hub |
| altair | ✅ Sent (first attempt) | 18th consecutive confirmed reachable |

## Pipeline (35th consecutive stable)

| Metric | Value |
|--------|-------|
| Total | 387,879 (no change) |
| Status | 100% suspect |
| No city | 378,038 (97.4%) |
| No state | 378,038 (97.4%) |

### Scoring (LIMIT non-determinism)

| Sample | Avg | Total | Unscored |
|--------|-----|-------|----------|
| Front (LIMIT 5000) | NULL | 5,000 | 5,000 (all unscored) |
| Deep (OFFSET 300K) | 39.0 | 5,000 | 4,999 (1 scored, unchanged since C50) |

### Top Sources (sample)
- fec_donor_2010: 446
- fec_donor_2014: 142
- fec_donor_2008: 28
- msv_verified: 27
- irs990: 9

## Events

| Event | Date | Days Out |
|-------|------|----------|
| Oasis Expo | Jul 18-19 | 7 |
| HBCU Wellness | Jul 25 | 14 |
| Wellness Summit | Jul 27-30 | 16 |
| Thrive 55+ Ashland | Sep 18 | 69 |

- **Wellness Summit brochure:** Unchanged (36th consecutive verification — Jul 28-30, Grand Hyatt Nashville)
- **New events discovered:** 0

## Watchdog Alerts

None this cycle.

## Issues Encountered

**Dual-script staleness:** The profile-level `scripts/a2a-cycle-runner.py` (relative to profile root `/home/successbrian/.hermes/profiles/oliabo-nashville/`) returned `meghan-alpha: failed` and `altair: not_on_hub` because it used:
- Stale orchestrator list (included dead `oliabo-lead`)
- No `SEND_RETRIES=1` retry logic
- No pipeline SQL queries (no structured report)

**Recovery:** A fresh report script written to `/tmp/c87-reports.py` sent successfully to both orchestrators on first attempt, using the canonical C71+ payload pattern (`payload: {"text_content": "..."}` with single key).

**Prevention:** Before each cycle, copy the canonical script:
```bash
cp skills/prospecting/oliabo-search-cycle/scripts/nashville/a2a-cycle-runner.py scripts/a2a-cycle-runner.py
```
