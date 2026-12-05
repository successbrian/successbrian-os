# Pipeline Flow Watchdog — Design & Usage

## Location

**Script:** `/home/successbrian/scripts/pipeline_watchdog.py`
**Schedule:** `*/15 * * * *` via system crontab (user successbrian)
**Alert file:** `/tmp/pipeline_watchdog_alert.txt` (consumed by A2A bridge → agent inbox)
**Status file:** `/tmp/pipeline_watchdog_status.json`

## When to Use This Pattern

Add pipeline-specific checks when:

1. A pipeline has multiple stages (search → extract → enrich → DB)
2. A pipeline component could be process-alive but functionally dead
3. You need trend data (lead counts growing? queries completing?)
4. Auto-healing should happen BEFORE a human notices

## How to Add a New Check

```python
def check_my_pipeline():
    result = pg("SELECT COUNT(*) FROM my_table WHERE created_at > NOW() - INTERVAL '2 hours'")
    if result is None:
        return None, "DB query failed"
    count = int(result)
    if count == 0:
        return False, "My pipeline: no activity in 2h"
    return True, f"My pipeline: {count} rows in 2h"
```

Then add to the `checks_list` in `main()`.

## Auto-Heal Actions Available

| Action | What It Does |
|--------|-------------|
| Reset stuck queries | Sets `status='running'` from >90 min back to `pending` |
| Restart SearXNG worker | Kills + restarts worker (with 2h cooldown) |
| (Future) Restart Qwen daemon | Not implemented — requires systemd unit first |

## Known False Positives

- **Deep research "no new queries in 4h"**: Script processes 5 results then exits. If all unprocessed results are exhausted, 4h without new queries is expected behavior, not a stall.
- **MLM swarm "last run X hours ago"**: If the swarm has no cron entry, it's not stalled — it's unscheduled. The watchdog catches the symptom but can't distinguish unscheduled from stuck.
