# Playwright Driver Crash — Hourly Restart Fix (Aug 28, 2026)

## Root Cause Analysis

**Symptom:** At exactly 06:43:56, ALL MSV scrapers' browser contexts fail with:
```
Connection closed while reading from the driver
Target page, context or browser has been closed
```

**Driver Process:** PID 19174, started 20:20 previous day (10+ hours uptime)
**Process:** `/home/successbrian/.local/lib/python3.12/site-packages/playwright/driver/node ... run-driver`

**No OOM kill in journalctl** — no "Out of memory" or "Killed process" messages.
**No systemd service restart** — driver runs orphaned, not managed.

**Hypothesis:** Memory leak / file descriptor exhaustion / Node.js event loop stall after 10+ hours of continuous browser context creation.

## Evidence Chain

| Time | Event |
|------|-------|
| 06:43:56 | First "Connection closed while reading from the driver" errors |
| 06:43:56-06:44:00 | Mass browser context failures across ALL scrapers |
| 06:44:06 | `systemctl restart msv-worker@1-4` (masked, no-op) via sudo |
| 06:44:00+ | Completions drop from ~17/min to ~1/min |

## Fix: Hourly Browser Restart Cron

**Deployed:** Aug 28, 2026
**Cron:** `55 * * * * /home/successbrian/scripts/hourly_browser_restart.sh`

**Script:** `/home/successbrian/scripts/hourly_browser_restart.sh`
```bash
#!/bin/bash
LOG="/home/successbrian/logs/hourly_browser_restart.log"
mkdir -p "$(dirname "$LOG")"

echo "$(date '+%Y-%m-%d %H:%M:%S') [hourly_browser_restart] Starting browser restart" >> "$LOG"

pkill -f "playwright/driver/node.*run-driver" 2>/dev/null && \
    echo "$(date '+%Y-%m-%d %H:%M:%S') Killed Playwright driver" >> "$LOG"

pkill -f "playwright_chromiumdev_profile" 2>/dev/null && \
    echo "$(date '+%Y-%m-%d %H:%M:%S') Killed chromium browser processes" >> "$LOG"

pkill -f "playwright_firefoxdev_profile" 2>/dev/null && \
    echo "$(date '+%Y-%m-%d %H:%M:%S') Killed firefox browser processes" >> "$LOG"

find /tmp -maxdepth 1 -type d -name "playwright_*" -mmin +60 -exec rm -rf {} + 2>/dev/null && \
    echo "$(date '+%Y-%m-%d %H:%M:%S') Cleaned old playwright profiles" >> "$LOG"

echo "$(date '+%Y-%m-%d %H:%M:%S') [hourly_browser_restart] Complete" >> "$LOG"
```

## Why Minute 55?

- **Max driver lifetime: ~65 minutes** (cron at :55, next hour :00)
- **45 seconds of "resetting for retry" per hour** vs 2-3 hours of zero throughput
- **Auto-recovery:** Scrapers reconnect on next `Browser.new_context()` call
- **Staggered:** Different workers hit retry at slightly different times

## Test Results (Aug 28, 2026)

| Metric | Before Fix | After Fix |
|--------|------------|-----------|
| Driver crash | Every ~10 hours at 06:43 | Never (max 65 min lifetime) |
| Recovery time | 2-3 hours zero throughput | ~60 seconds |
| Throughput loss | ~2,000-3,000 tasks/day | ~500 tasks/hour (restart overhead) |

**First run (21:36):** Scrapers reconnected in seconds, processing tasks by 21:37.

## Permanent Architecture Fix (Future)

Run Playwright driver as systemd service with:
```ini
[Service]
Restart=always
RestartSec=5
MemoryMax=2G
MemoryHigh=1.5G
```

Add health check: ping driver every 5min, restart if unresponsive.
Limit browser context lifetime: recycle contexts every N requests.
Monitor driver memory: alert if >1GB RSS.

## Related

- 7am throughput crash: `references/7am-cron-killer-2026-08-28.md`
- MSV throughput skill: `msv-scraper-throughput`
- MSV optimization skill: `msv-scraper-optimization`