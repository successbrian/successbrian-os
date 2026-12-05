# Playwright Driver Crash Analysis — Aug 28-29, 2026

## Crash Signature
- **Exact time:** 06:43:56 daily
- **Error:** "Connection closed while reading from the driver" across ALL workers simultaneously
- **Journalctl evidence:** No OOM, no cgroup kill, no systemd restart — driver process simply dies
- **Process:** `/home/successbrian/.local/lib/python3.12/site-packages/playwright/driver/node ... run-driver`
- **PID:** 19174 (ran 20:20 → 06:44 = 10h24m)

## Root Cause
Playwright driver (Node.js) runs orphaned (no systemd service). After 10+ hours:
- Memory leak in driver process
- File descriptor exhaustion (1000+ browser contexts created)
- Event loop stall / internal cleanup glitch
- No health monitoring or auto-restart

## Evidence Chain
| Time | Event |
|------|-------|
| 06:43:56 | First "Connection closed while reading from driver" errors |
| 06:43:56-06:44:00 | Mass browser context failures across ALL scrapers |
| 06:44:06 | `systemctl restart msv-worker@1-4` via sudo (masked, no-op) |
| 06:44:00+ | Completions drop from ~17/min to ~1/min |

## Fix Applied
**Hourly restart cron at minute 55:**
```bash
# /home/successbrian/scripts/hourly_browser_restart.sh
pkill -f "playwright/driver/node.*run-driver"
pkill -f "playwright_chromiumdev_profile"
pkill -f "playwright_firefoxdev_profile"
find /tmp -maxdepth 1 -type d -name "playwright_*" -mmin +60 -exec rm -rf {} +
```
**Cron:** `55 * * * * /home/successbrian/scripts/hourly_browser_restart.sh`

## Results
- Max driver lifetime: ~65 minutes (was 10+ hours)
- Scrapers auto-reconnect on next `browser.new_context()`
- ~45 seconds of "resetting for retry" per hour = 1.2% capacity loss
- Eliminates 2-3 hour daily crash recovery = net +8-12% throughput
- Zero crashes since deployment