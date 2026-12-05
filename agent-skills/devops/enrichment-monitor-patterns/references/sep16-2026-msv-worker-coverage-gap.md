# msv-worker@6-10 Coverage Gap — Sep 16, 2026

## Discovery
During routine enrichment service monitor run at 09:11 CDT, all 44+ monitored services reported healthy (0 restarts, ~5s completion). However, `msv-worker@6` through `msv-worker@10` were genuinely inactive with 0 processes — completely invisible to the monitor because only `msv-worker@1-3` were in the SERVICES list.

Discovered during manual inspection ~10 minutes after the monitor run when checking why msv-worker processes weren't visible.

## Root Cause
Worker scaling (deploying `msv-worker@4` through `msv-worker@10`) was done without updating the monitor's hard-coded SERVICES list in `enrichment_service_monitor.py`.

## Impact
- 5 active enrichment workers were unmonitored for an unknown period
- Any crash of these workers would NOT trigger auto-restart
- A clean monitor run (0 restarts, fast exit) did NOT prove full coverage

## Fix
- Added `msv-worker@4.service` through `msv-worker@10.service` to SERVICES list (now 57 total services)
- Manually restarted all 5 inactive workers (reset-failed + start)
- Verified with AST-based check: all 10 workers present, no duplicates, original entries intact
- Verified all 5 workers now have 1 running process each

## Prevention
- Run `python3 scripts/verify-services-coverage.py` after any worker scaling change AND at minimum once per day during cron delivery
- See pattern `msv_worker_coverage_gap` in enrichment-monitor-patterns SKILL.md
- Cross-reference: `wildcard_worker_services_not_in_monitor` pitfall in enrichment-pipeline-diagnostics
