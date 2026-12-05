# SBOS Monitor Thresholds Updated for 30K/day Target - Sep 3, 2026

## Summary
Updated SBOS Autonomous Monitor thresholds to align with 30K/day MSV target (was 10K/day).

## Changes Made
1. **MSV_MIN_HOURLY**: Increased from 400 to 1250 (30,000/day ÷ 24 hours)
2. **MSV_CRITICAL_HOURLY**: Increased from 200 to 625 (half of target)
3. **Firefox scrapers decommissioned**: Removed msv-firefox@1..4 from health checks
4. **Service count updated**: ALL_SCRAPERS now 28 services (8 verified + 20 chromium)

## Context
- Prior to Sep 3, 2026: Monitor was targeting 10K/day MSV production
- After Sep 3, 2026: Monitor targets 30K/day MSV production  
- Current production: ~400/hr MSV (9,600/day) = 32% of new target

## Verification
- Thresholds verified in sbos_monitor.py lines 25-26
- Firefox scraper list verified empty in sbos_monitor.py line 34
- Service composition verified: 8 verified + 20 chromium = 28 total

## Related References
- See `references/msv-production-check-fix-aug30-2026.md` for MSV production monitoring details
- See `references/stale-request-monitoring-blindspot.md` for monitoring blind spot context