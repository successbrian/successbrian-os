# thatsthem_slow_scraper Watchdog Runbook

## Process Check
```bash
pgrep -f thatsthem_slow_scraper
```
Returns PID(s) if running, empty if not.

## Restart (if not running)
```bash
nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```

## Status Check (if running)
```bash
ps -p <PID> -o pid,ppid,etime,cmd
tail -5 /home/successbrian/thatsthem_alpha.log
date +%H:%M:%S
```
Compare last log timestamp to current time — if >2 minutes stale with a live PID, the scraper is likely stuck mid-cycle (common after Cloudflare block).

## Second Brain Write-back
- Category: `system_state`
- Tags: `{thatsthem, scraper, tracey, system_state, alpha, watchdog}`
- Expiry: 7 days
- Confidence: `high` when verified from live data

## Multi-Node Note
Alpha and Zero have different public IPs. Both run at 1 req/min simultaneously — no staggering required.
