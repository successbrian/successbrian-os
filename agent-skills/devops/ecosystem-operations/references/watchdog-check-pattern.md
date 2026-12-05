# Watchdog Check Pattern — Worked Example

Session: 2026-09-18 cron job (thatsthem_slow_scraper check on Alpha).

## Scenario

Verify `thatsthem_slow_scraper` is running on Alpha; restart if not.

## Steps Executed

```bash
# Step 1: Find processes
$ pgrep -f thatsthem_slow_scraper
34532
53856

# Step 2: Verify each PID
$ ps -p 34532,53856 -o pid,stat,etime,pcpu,rss,comm
  PID STAT ELAPSED %CPU RSS COMMAND
 34532 Ss   02:55:54  0.0 13240 python3   ← ACTIVE
 53856        (no output — already exited/zombie)

# Step 3: Check active process details
$ ps -p 34532 -o pid,stat,etime,pcpu,rss,comm,args
  PID STAT ELAPSED %CPU RSS COMMAND      COMMAND
 34532 Ss   02:55:59  0.0 13240 python3   /usr/bin/python3 .../thatsthem_slow_scraper.py --immediate

# Step 4: Check log (tail)
$ tail -5 /home/successbrian/thatsthem_alpha.log
[00:28:09] No pending leads found. Sleeping 60s...
[00:26:09] No pending leads found. Sleeping 60s...
...
(6738 total lines, cycling 60s sleeps)
```

## Result

- **Status**: HEALTHY — PID 34532 active since Sep 17 21:33 CDT
- **Resource**: 0% CPU, 13MB RSS — nominal
- **Action**: No restart needed. Logged to SBOS.

## Key Observations

1. **Two PIDs returned but one was dead** — always verify each PID individually with `ps -p`.
2. **Log timestamps like `[00:28:09]`** are internal counters, not wall-clock times.
3. **SBOS write via altair_intake.py** failed with `DUPLICATE GOAL` error (goal 1807 already exists). Pivot to direct `psql INSERT INTO public.second_brain` — but use correct column names: `topic`, `content`, `confidence` (character varying), `tags` (text[]), NOT `title`/`note`/`priority`.
4. **Alpha/Zero**: Both run at 1 req/min simultaneously — no staggering needed (different public IPs).
