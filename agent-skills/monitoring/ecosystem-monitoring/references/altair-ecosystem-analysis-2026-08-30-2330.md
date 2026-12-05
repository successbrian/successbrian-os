# 23:30 CDT :30 Past Hour Ecosystem Analysis — Aug 30, 2026

## Summary
- **DealsDesk DORMANT** — 0 outbox messages in 34h (last Aug 29 13:33). Gateway RUNNING (PID 27300, restarted Aug 29) but cron scripts not producing.
- **FIXED: Price-sync cron** — `/etc/cron.d/dealsdesk-price-sync` had invalid `--store` flag causing silent failure every 6h since at least Aug 24. Script `sync_price_history_from_listings.py` has no `--store` arg. Removed flag; dry-run now works (would sync 200+ price points from `marketplace_listings`).
- **DL360 snipe rate-limited** — eBay API 429, script exhausting retries. Alerts sent: 0.
- **successbrian-svc HEALTHY** — PID 46429, 3d uptime, actively delivering (5 msgs to meghan-alpha at 23:31:34).
- **Meghan ACTIVE** — `meghan-alpha`: 8,630 msgs/24h, last 23:31:34. Stale `meghan` (no suffix): dead since Aug 22.
- **AnythingLLM** — Port 3000 = SPA HTML (no API). Port 8089 = JSON health `{"status":"ok"}`. API auth/key status unknown.
- **Disk** — 82% (327GB free / 1.8T). **RAM** — 18/90GB used, 71GB available.
- **Model fallbacks WORKING** — KiloCode chain: glm-5.2 404 → minimax → 503 → nemotron-3-ultra.

## Key Discovery: Broken Cron Pattern
**Pattern**: System crontab entries with invalid flags that cause silent failures (exit code 2 from argparse) but cron daemon logs no error because stderr goes to log file that isn't monitored.

**Detection**:
```bash
# Check cron log for argparse errors
grep -i "unrecognized arguments" /var/log/sbos/price-sync.log

# Or run the script manually with --help to see valid args
python3 /path/to/script.py --help
```

**Fix**: Remove invalid flag from crontab entry. Test with `--dry-run` or `--help` before re-enabling.

## AnythingLLM Port Correction
Skill says port 3000 returns `{"online":true}` on `/api/ping`. **Actual**: Port 3000 returns full SPA HTML (React app). Port 8089 returns JSON `{"status":"ok","timestamp":"..."}`. Port 8080 returns `{"detail":"Not Found"}` (FastAPI service, not AnythingLLM). Need API key discovery for agent KB pushes.

## DealsDesk Data Location
`leads_db` has NO DealsDesk tables. DealsDesk data in `leads_db.altair` schema: `agent_dreams`, `content_queue`. No `flip_items`, `marketplace_listings`, or `deal_pipeline` in `leads_db`. These may be in `ecosystem_central` (has `marketplace_listings`, `deal_pipeline`, `flip_items` in `public` schema).

## Questions Pushed to Brian (priority=3)
1. DealsDesk dormancy — investigate cron scripts (4hr_sweep_grader, ai_deal_hunter, auction_snipe_scan) or expected?
2. AnythingLLM API — endpoint/key for agent KB pushes and workflows?