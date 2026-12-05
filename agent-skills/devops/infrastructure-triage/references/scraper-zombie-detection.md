# Scraper Zombie Process Detection

## The Pattern

A scraper process appears in `pgrep` but is actually dead — 0% CPU, stale log file, no work being done. This blocks cron-based watchdog restarts because the watchdog sees the PID and assumes the scraper is running.

## Detection Sequence

### 1. pgrep finds processes — but are they the RIGHT ones?

```bash
pgrep -af thatsthem
```

**Pitfall:** `pgrep -f` matches ANY substring in the command line. On K11-Alpha, both of these match `thatsthem`:
- MSV scrapers: `/home/people_enricher/scrapers/msv/thatsthem_scraper.py`
- Tracey Biller slow scraper: `~/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py`

Always check the **full command path** in the pgrep output to distinguish which scraper you're looking at.

### 2. Check CPU — 0.0% after minutes = zombie

```bash
ps -o pid,etime,%cpu,cmd -p <PID>
```

A healthy scraper should show non-zero CPU% periodically (it's making HTTP requests). If CPU% is **0.0%** and elapsed time is hours, the process is almost certainly hung.

### 3. Check log staleness — the definitive test

```bash
stat /path/to/scraper.log | grep Modify
tail -5 /path/to/scraper.log
```

If the log's `Modify` timestamp is from yesterday (or hours ago) but the process has been "running" for hours, the scraper is dead. This is the single most reliable signal — a scraper that's actually working writes to its log at least every 60 seconds.

### 4. Check for cron-based respawning

```bash
hermes cron list | grep -i <scraper_name>
```

If a Hermes cron job watches this scraper, it may auto-restart it on a schedule. Check the cron schedule before killing — you may need to kill AND restart in one sequence before the cron fires again.

## Fix Sequence

```bash
# 1. Kill ALL matching processes (including shell wrappers and python children)
pkill -9 -f thatsthem_slow_scraper
sleep 2
pgrep -f thatsthem_slow_scraper || echo "ALL CLEAR"

# 2. If processes respawn, check the cron
hermes cron list | grep -i thatsthem

# 3. Start fresh (Hermes blocks nohup — use background=true instead)
# In Hermes: terminal(command="python3 /path/to/scraper.py --immediate > /path/to/log 2>&1", background=true)
```

## Hermes-Specific: nohup is blocked

Hermes prevents `nohup`, `disown`, `setsid`, and trailing `&` in terminal commands. Use `background=true` to launch long-running daemons:

```
terminal(command="python3 scraper.py --immediate > scraper.log 2>&1", background=true)
```

For scrapers that run indefinitely, omit `notify_on_complete=true`.

## Verification After Restart

```bash
# Wait 65+ seconds for the first scrape cycle to complete
sleep 65
tail -5 /path/to/scraper.log
```

Look for:
- "Entering 24/7 loop..." — initialization complete
- "Checking: <name> (city, ST) [phone: <number>]" at ~60s intervals — actively scraping

## Real Case (Aug 12, 2026)

Tracey Biller That's Them slow scraper on K11-ALPHA:
- **pgrep:** 3 PIDs matched (8349 shell wrapper, 8360 python, 25067 dead)
- **ps:** 0.0% CPU for 4h12m
- **log stat:** last modified Aug 11 19:51 (yesterday)
- **log tail:** ended with "Terminated" — scraper was killed but shell wrapper survived as orphan
- **Root cause:** Scraper was terminated but shell wrapper + python child survived. Cron couldn't restart because pgrep still matched.
- **Fix:** `pkill -9 -f thatsthem_slow_scraper`, then restart via `terminal(background=true)`
- **Post-fix:** 2,384 pending leads, actively scraping at 1 req/min
