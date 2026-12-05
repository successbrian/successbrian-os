# Scraper Watchdog Check Pattern

## Quick Detection

```bash
# Check if scraper is running
pgrep -f thatsthem_slow_scraper

# If running, verify process age and check log timestamps
ps -p <PID> -o pid,etime,cmd --no-headers
tail -20 /home/successbrian/thatsthem_alpha.log
```

## Automated Restart Pattern

When the process is missing, restart with proper background execution in Hermes:

```bash
nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```

**Important:** In Hermes, use `terminal(background=true)` instead of shell-level `nohup &` to avoid the "shell-level background wrappers" error. The process will be tracked and you can verify with `pgrep` afterward.

## Log Interpretation

Current scraper status indicators:
- `Pending leads: N` — Number of phone-only leads remaining
- `Estimated time at 1/min: N minutes` — Rough runtime estimate  
- `RATE LIMITED! Waiting 1 hour before retry.` — IP blocked, normal backoff
- `Checking: {name}` — Currently processing this lead

## Expected Behavior on Restart

When a rate-limited IP resumes:
1. First request may still trigger 429 (IP still blocked)
2. Backoff is 60 minutes regardless
3. After backoff, scraping resumes normally
4. Do NOT restart repeatedly during IP block — it's ineffective