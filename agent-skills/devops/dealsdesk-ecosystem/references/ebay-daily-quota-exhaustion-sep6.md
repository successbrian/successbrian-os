# DealsDesk eBay Daily Quota Exhaustion — Sep 6 2026

## Discovery
During the :30 ecosystem analysis on Sep 6 05:31 CDT, DealsDesk showed:
- 0 outbox entries in 24h (last: Sep 4 23:14)
- 305 new listings in DB today (total 39,651 in `ecosystem_central.marketplace_listings`)
- Agent cycles running every 15min but 0 hits

## Root Cause
eBay Browse API returns `errorId 2001` — **"DAILY QUOTA EXHAUSTED"**

```
[2026-09-06 01:35:14] eBay DAILY QUOTA EXHAUSTED (errorId 2001) — 
pausing all eBay searches until 2026-09-07T00:00:00+00:00 UTC 
(hard daily cap, backoff is pointless)
```

## Key Distinction: Rate-Limit vs Quota Exhaustion
| Aspect | Rate-Limit | Daily Quota |
|--------|------------|-------------|
| Duration | Temporary (15s-5min backoff) | Hard stop until midnight UTC |
| Agent behavior | Backs off, retries | Stops searching entirely |
| Log signature | `Rate limited — backing off 15s` | `DAILY QUOTA EXHAUSTED — pausing all eBay searches` |
| Recovery | Automatic | Wait for UTC midnight reset |

## Current State
- Quota resets: **2026-09-07T00:00:00 UTC** (19:00 CDT Sep 6)
- PID lock resolved: Stale PID 61316 blocked restarts (counter 394→400), now clean at PID 51700
- **No alternative sourcing active** — DealsDesk is single-source eBay only

## Detection
```bash
# Quick check
journalctl -u dealsdesk-agent -n 5 | grep -c "DAILY QUOTA EXHAUSTED"

# Full verification
SELECT count(*) FROM ecosystem_central.marketplace_listings 
WHERE created_at > NOW() - INTERVAL '24 hours';
-- Returns 305 today despite quota (lagged/pre-quota writes)
```

## Open Question (Pushed to Brian)
> Should alternative sourcing (Craigslist, FB Marketplace, other APIs) be enabled during quota blackout periods?

## Related Files
- `dealsdesk_agent.py` — CYCLE_S=900, SCAN_INTERVAL_S=3600, quota detection logic
- `references/cron-30-aug30-session-findings.md` — rate-limit pattern (distinct from quota)