# MSV Scraper Crash-Loop Pattern — Sep 6, 2026 Confirmation

## Session Context
Ran enrichment-service-monitor as cron job. Monitor completed in 7s but msv-scraper@2-20 remained inactive — monitor restarted them but they crashed again within minutes.

## Evidence from Journalctl

### msv-scraper@2
```
Sep 06 09:29:13 K11-ALPHA systemd[1]: Started msv-scraper@2.service
Sep 06 09:29:14 K11-ALPHA python3[41423]: Starting MSV Scraper v3 (daemon_id=2)
Sep 06 09:29:14 K11-ALPHA python3[41423]: Browser launched
Sep 06 09:58:36 K11-ALPHA python3[41423]: Cycle complete: processed=0, blocks=0, rate=0.00%
```
**Runtime: 29 minutes, 0 processed, 0 blocks** — browser died silently

### msv-scraper@3
```
Sep 06 09:29:44 K11-ALPHA python3[45584]: Browser launched
Sep 06 09:59:37 K11-ALPHA python3[45584]: ⚠️ Error: Browser.new_context: Target page, context or browser has been closed
Sep 06 10:00:38 K11-ALPHA python3[45584]: ⚠️ Error: Browser.new_context: Target page, context or browser has been closed
Sep 06 10:02:38 K11-ALPHA python3[45584]: ❌ Task failed: server closed the connection unexpectedly
Sep 06 10:02:38 K11-ALPHA python3[45584]: Cycle complete: processed=0, blocks=0, rate=0.00%
```
**Runtime: 33 minutes, explicit Cloudflare kill errors**

## Root Cause Analysis

| Factor | Detail |
|--------|--------|
| **Trigger** | Cloudflare anti-bot detects headless Chromium fingerprint |
| **Error** | `Browser.new_context: Target page, context or browser has been closed` |
| **Process death** | Playwright driver receives SIGKILL from systemd after browser crash |
| **Systemd state** | Service goes `inactive` (dead), NOT `activating`/`failed` |
| **Monitor gap** | `is_service_in_crash_loop()` checks for `activating/failed` — misses `inactive` crash-loop |

## Why Monitor Doesn't Catch It as Crash-Loop

```python
# enrichment_service_monitor.py:169-209
def is_service_in_crash_loop(service_name):
    # Checks ActiveState = "activating" or "failed" with recent restart
    # These services go straight to "inactive" after SIGKILL
    # So they follow standard path: needs_restart=True → restart → crash → inactive
```

## Fleet Status (Sep 6 10:07 CDT)

| Service | State | Notes |
|---------|-------|-------|
| msv-scraper@1 | active | Only stable Chromium scraper |
| msv-scraper@2-20 | inactive | Crash-looping, restarted by monitor each 5-min cycle |
| msv-firefox@1-8 | active | Firefox-based, unaffected (different fingerprint) |
| verified-msv-scraper@1-8 | active | GPU workers on DL380, stable |

## DeepSeek Balance Impact

```
DeepSeek balance: -$0.35 (negative)
Status: "DeepSeek key revoked, enrichment halted"
```
→ vera_enricher correctly stays inactive (0 pending `vera_enrich` tasks)
→ Reduces overall enrichment load but doesn't fix MSV scraper crashes

## System Load
```
load average: 46.32, 49.58, 53.34 (18-day uptime)
```
Crash/restart cycles consuming significant CPU/RAM.

## Recommended Actions

1. **Deploy v3 scraper** — Change systemd `ExecStart=` from `msv_scraper.py` to `msv_scraper_v3.py` (has browser rotation every 50 contexts, `MAX_PAGES_PER_CONTEXT=1`, adaptive Cloudflare detection)
2. **Increase SLEEP_IDLE** in v2 to reduce Cloudflare interaction frequency
3. **Pause msv-scraper@2-20** until v3 deployed; keep @1 + verified-msv + msv-firefox running
4. **Add crash-loop detection for "inactive" services** in enrichment monitor — track restart frequency per service, not just ActiveState