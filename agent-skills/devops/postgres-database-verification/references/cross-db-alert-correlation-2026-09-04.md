# Cross-Database Alert Correlation — Sep 4 2026 Session

## Problem

Production alert fires in `ecosystem_central` for `vera_enricher` throughput=0.
Agent's instinct: restart the systemd service.

## Why that's wrong (this session's finding)

The vera_enricher service is **designed to exit** when its task queue is empty:
- Systemd status: `inactive (dead)` with `status=0/SUCCESS` (graceful exit, not a crash)
- Journal shows: "Queue exhausted after 5 cycles, exiting gracefully"
- **But a manual process (PID 28911) is still running** outside systemd:
  ```
  /home/successbrian/.hermes/hermes-agent/venv/bin/python -u \
    /home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5 \
    --max-queries 4 --sleep 300
  ```

## The fix — cross-database verification

1. **Check the WORK database, not the alert database.**
   - Alerts live in: `ecosystem_central`
   - Task queue lives in: `people_unified.people.tasks`
   - Query the source of truth:
     ```sql
     SELECT COUNT(*) FROM people.tasks
     WHERE task_type = 'vera_enrich' AND status IN ('pending', 'in_progress');
     -- Result: 0 — queue is genuinely empty
     ```

2. **Check the process table** — a manual process may still be running even if systemd says dead:
   ```bash
   ps -eo pid,etime,stat,rss,cmd | grep vera_enricher
   # PID 28911, started 06:47 ago, status Ss, 21MB RSS — alive and sleeping
   ```

3. **If queue is empty AND service exited gracefully → false positive.**
   Mark alerts resolved, do NOT restart.

## Reproduction recipe

```bash
# 1. Check systemd status
systemctl status vera_enricher

# 2. Check journal for graceful exit
journalctl -u vera_enricher --no-pager -n 20

# 3. Check task queue in WORK database
psql -d people_unified -U successbrian -c \
  "SELECT task_type, COUNT(*) FROM people.tasks WHERE task_type ILIKE '%vera%' GROUP BY task_type"

# 4. Check if process is running outside systemd
ps -eo pid,etime,stat,rss,cmd | grep vera_enricher

# 5. If 0 pending tasks → resolve the alerts, don't restart
```

## Key takeaway

Alert monitors only see their own database. When a throughput alert fires, the
actual work queue may be in a different database entirely. Always verify in the
work database before taking corrective action.
