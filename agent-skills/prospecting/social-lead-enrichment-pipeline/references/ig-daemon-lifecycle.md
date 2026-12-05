# Instagram Scraper Lifecycle & Account Block Handling

## Account Status

**Primary account:** `nodeameghan` — temp-blocked since June 9, 2026
**Backup account:** `node0meghan` — ready but untested
**22 profiles** scraped into `ig_network` before block hit

## The Block Problem

When Instagram blocks an account, the daemon must STOP hitting the API. The old daemon (`ig_daemon.py`) was hammering every ~60 seconds with 403 errors, generating 23,000+ log lines and **extending the block duration** because Instagram saw the same blocked account still pounding.

## Fix: Kill the Daemon, Let Cooldown Run

```bash
# Find and kill the daemon
ps aux | grep ig_daemon
kill -9 PID

# Verify it's dead
ps aux | grep ig_daemon | grep -v grep
```

## Replacement: Hourly Cron Ping (Not Continuous Daemon)

Instead of a 24/7 daemon, an hourly Hermes cron job checks if the block has lifted:

```json
{
  "id": "ig-login-check",
  "schedule": "0 * * * *",  // hourly at :00
  "profile": "instagram-scraper",
  "prompt": "Try to log into Instagram. If login succeeds, alert altair via A2A."
}
```

This sits quietly 99.9% of the time instead of hammering.

## When Cooldown Lifts

1. Login check succeeds
2. Alert altair via A2A: "IG COOLDOWN CLEARED"
3. Start scraping @sipology followers at 1-2 req/sec
4. Rotate between nodeameghan and node0meghan to avoid hitting rate limits
5. Save to `oliabo_scout_leads` with source='instagram_sipology_follower'

## Rate Limits

- Max: 1 request per 5 seconds (12/min)
- Rate-limit is applied at account + IP level together
- Fresh accounts needed after a permanent block
- @sipology has 18K followers — will take multiple sessions

## Accounts Available

- `nodeameghan` — main account, currently blocked
- `node0meghan` — backup account, ready to use

## Fresh Accounts

If both accounts get blocked, fresh Instagram accounts are needed. Instagram Lite APK on Redroid emulator is the backup infrastructure for account creation.
