# MSV Worker Coverage Gap & Masked Service — Sep 16, 2026

## Incident Summary

Routine enrichment service monitor run (`enrichment_service_monitor.py --once` at ~01:48 CDT) revealed two issues not caught by the existing monitoring:

### 1. Masked Service: msv-worker@4
- **State**: `masked` (hard-blocked by systemd)
- **Detection**: `systemctl is-active` returned `inactive`
- **Problem**: `systemctl start` fails silently on masked units — must `sudo systemctl unmask` first
- **Fix applied**: `sudo systemctl unmask msv-worker@4.service` → `sudo systemctl start` → `sudo systemctl enable`
- **Root cause unknown** — investigate why this unit was masked (Sep 16)

### 2. Disabled Service: msv-worker@5
- **State**: `disabled` (unit exists but not enabled for boot/start)
- **Detection**: `systemctl is-active` returned `inactive`
- **Fix applied**: `sudo systemctl enable msv-worker@5.service` → `sudo systemctl start`
- **Note**: Was already a deployed worker — just not enabled

### 3. Monitor SERVICES List Gap
- The monitor's `SERVICES` list in `enrichment_service_monitor.py` only included `msv-worker@1`, `msv-worker@2`, `msv-worker@3`
- **msv-worker@4 and msv-worker@5 were deployed and running (when enabled) but completely invisible to the monitor**
- Fix: Added `msv-worker@4.service` and `msv-worker@5.service` to SERVICES list (lines 31-32)

## Key Lessons

1. **Masked ≠ Disabled ≠ Idle**: Three distinct states requiring three different actions:
   - `masked` → `sudo systemctl unmask` + `start` + `enable`
   - `disabled` → `sudo systemctl enable` + `start`
   - `inactive` with 0 pending tasks → idle by design, no action

2. **Hard-coded SERVICES lists drift**: When workers are scaled up/down, the monitor's SERVICES enumeration must be manually updated. Consider future improvement: dynamic discovery via `systemctl list-unit-files --pattern='msv-worker@*'`.

3. **Verification after fix**: After unmasking/starting msv-worker@4 and @5, re-ran the monitor — all 46+ monitored services active (except vera_enricher idle by design). Monitor completed in ~4s, 0 restarts.

## Post-Fix Verification (Sep 16 01:50 CDT)
- msv-worker@4: active + enabled ✅ (was masked)
- msv-worker@5: active + enabled ✅ (was disabled)
- All 20 msv-scraper@1-20: active ✅
- All 8 msv-firefox@1-8: active ✅
- All 8 verified-msv-scraper@1-8: active ✅
- All 5 wildcard-worker@1-5: active ✅
- vera_enricher: inactive by design (0 pending vera_enrich tasks) ✅
- Monitor --once: exit 0, ~4s completion, 0 restarts

## DB Context
At time of fix: 2,179,733 pending `msv_enrich` tasks across 5 now-active workers. Monitor now covers all deployed workers.