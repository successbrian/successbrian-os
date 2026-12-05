# Finding Missing Cron Entries — Pipeline Stall Diagnostic

When a pipeline watchdog detects that a periodic script has stalled but the process isn't crashed, the most likely cause is: the script ran its single pass and exited, and there's no cron job to kick it again.

## The Signal

Watchdog says "X stalled" but:
- The script file exists and runs fine when invoked manually
- The script's output log shows clean completion (no crash, no traceback)
- No cron entry exists for it (not in crontab -l, not in /etc/cron.d/, not in Hermes jobs.json)

## The Pattern

Scripts designed for periodic execution share these traits:
- if __name__ == "__main__": main() — CLI entry point, no daemon loop
- No while True: or infinite sleep — runs once and exits
- Docstring says "runs every N minutes" but has no cron
- May track its own last_cycle timestamp in a JSON or DB file (stall indicator)

## Diagnostic Steps

```
# 1. Check user crontab for the script
crontab -l | grep -i "script_name"

# 2. Check system cron.d
ls /etc/cron.d/

# 3. Check Hermes cron
cat ~/.hermes/profiles/*/cron/jobs.json 2>/dev/null | grep -i "script_name"

# 4. Verify the script's last log entry isn't a crash
tail -5 /path/to/script_log.log

# 5. Check if the script is designed as a single-pass CLI entry point
head -5 script.py
```

## Fix Pattern

```
# Add to user crontab (preserving existing jobs)
(crontab -l; echo "*/N * * * * /usr/bin/python3 /abs/path/to/script.py >> /abs/path/to/log.log 2>&1") | crontab -

# Verify
crontab -l

# Kickstart immediately (run once to verify)
python3 /abs/path/to/script.py
```

## Common Scripts That Fall Into This Trap

- deep_research_loop.py — processes 5 unprocessed SearXNG results/run, exits. Needs */10 * * * *.
- mlm_swarm.py — generates 15 queries/cycle from knowledge base, exits. Needs */30 * * * *.
- Any script with "runs every N" in its docstring — verify before declaring it operational.

## Prevention

When deploying a new periodic script, before declaring it running:
1. Check docstring for "runs every N" language
2. Verify a cron/hook/service kicks it before the first test run
3. Add the cron entry first, then run the script once manually
4. Wait 1-2 cycles and verify output appears
