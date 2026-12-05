# Instagram Scraper Daemon — Rate-Limited State (June 25, 2026)

## Current State
- **Daemon running on:** K11-ALPHA as user systemd service (`instagram-scraper.service`)
- **Uptime:** 21+ hours (started June 24, 2026 15:34)
- **Current task:** `scrape-sipology-followers` — scraping @sipology
- **Queue depth:** 1 task, 0 distributors found

## Database Status
```
total | distributors | follows_sipology
-------+--------------+------------------
    22 |            0 |                4
```

The 22 profiles were inserted during earlier successful runs before rate limiting hit.

## Failure Pattern (Visible in logs)
```
Cycle 921: Processing task 'scrape-sipology-followers' — scraping @sipology
Getting user info for @sipology
[WARNING] Public user lookup failed, falling back to private API: Max retries exceeded (429 error responses)
[403] GET .../users/sipology/usernameinfo/ (385.0.0.47.74, OnePlus 6T Dev)
Session expired, re-initializing...
Loaded instagrapi session from file
No followers returned - may need login session. Will retry.
```

## Key Insight
Even after 21 hours of retries (cycles 8065-9210+), the account is still blocked. The session loads successfully but every API data call returns 403. The daemon auto-reinitializes but gets the same stale session — login success ≠ API access.

## Recommended Action
1. **Kill the daemon** — continuous retries prevent cooldown recovery
2. **Wait 24-72 hours** after last successful scrape before restarting
3. **Use hourly login check cron job** to detect when block lifts
4. **Consider Redroid fallback** for fresh account/IP combination