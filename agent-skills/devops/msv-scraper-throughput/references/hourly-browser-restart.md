# Hourly Browser Restart — Crash Timeline (Aug 28, 2026)

## Incident
Playwright driver (PID 19174) ran for 10+ hours, accumulating memory leaks.
At 06:44:06, systemd restarted msv-worker@1-4 (masked, no-op), but the
actual crash was Playwright driver death at 06:43:56.

## Evidence
- **06:43:56**: First "Connection closed while reading from the driver"
- **06:44:06**: sudo systemctl restart msv-worker@1-4 (masked, no-op)
- **06:44:00+**: Completions dropped from ~17/min to ~1/min

## Root Cause
Playwright driver (node cli.js run-driver) has no memory cap or lifecycle management.
After 10+ hours of continuous browser context creation/destruction, it crashes,
taking down all 4 scraper workers simultaneously.

## Fix
Hourly cron at :55 kills driver + browser processes + cleans /tmp profiles.
Workers auto-reconnect to fresh driver on next task claim.

## Verification (test run at 21:36)
- Killed Playwright driver
- Workers reconnected within 60s
- New browser processes spawned
- Log: `/home/successbrian/logs/hourly_browser_restart.log`
