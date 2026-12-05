# Firefox Scrapers Decommissioned - Sep 3, 2026

## Summary
Documented that MSV Firefox workers (`msv-firefox@1..4`) were deliberately scaled down and are no longer part of the active scraper pool.

## Changes Made
1. **Updated FIREFOX_SCRAPERS list**: Changed from `[f"msv-firefox@{i}" for i in range(1, 5)]` to empty list `[]`
2. **Updated ALL_SCRAPERS composition**: Now only includes verified (8) + chromium (20) = 28 total services
3. **Updated health check logic**: Monitor no longer alerts on Firefox services as unhealthy/stale

## Context
- Per skill documentation pitfall #10 (Sep 2, 2026): "MSV Firefox workers (`msv-firefox@1..4`) were deliberately scaled down; expected count is 0, not 4. Do NOT restart or re-enable them based on a missing-unit alert."
- Prior to Sep 3, 2026: Monitor was incorrectly alerting on decommissioned Firefox services
- After Sep 3, 2026: Monitor correctly ignores Firefox services (expected count: 0)

## Verification
- FIREFOX_SCRAPERS list verified empty in sbos_monitor.py
- ALL_SCRAPERS now contains 28 services (8 verified + 20 chromium)
- Health check correctly reports healthy when Firefox services are stopped

## Related References
- See skill documentation for detailed explanation of Firefox decommissioning
- See `references/thresholds-updated-for-30k-target-sept3-2026.md` for threshold update context