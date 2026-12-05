# Holehe Task Generator — Reference (Aug 9, 2026)

## Overview
Standalone systemd service (`holehe-task-generator.service`) running every 5 minutes. Creates `holehe_enrich` tasks for all people with emails but no holehe results. Independent of MSV pipeline.

## Service
**File:** `/etc/systemd/system/holehe-task-generator.service`
**Script:** `/home/successbrian/scripts/holehe_task_generator.py`
**Interval:** 5 minutes (configurable via `SLEEP_INTERVAL`)
**Batch size:** 500 tasks per cycle (configurable via `BATCH_SIZE`)

```bash
# Service management
sudo systemctl status holehe-task-generator
sudo systemctl restart holehe-task-generator
sudo journalctl -u holehe-task-generator -f
```

## Functionality
1. **Counts missing** — People with emails but no `holehe_enrich` task (pending/completed/in_progress)
2. **Retries failed** — Resets failed `holehe_enrich` tasks (handles missing `retry_count`/`error_message`/`worker_id` columns)
3. **Creates tasks in batches** — 500 per cycle, up to ~400K missing on first run
4. **Sleeps 5 minutes** — Continuous loop

## First Run Results (Aug 9, 2026)
- Missing: 394,019 people
- Failed to retry: 588
- Created: 8,565 pending tasks in first cycle (~17 batches of 500)
- Rate: ~500 tasks per 5-8 seconds
- Service running as `holehe-task-generator.service`

## Schema Compatibility
Handles missing columns gracefully:
- `retry_count` — may not exist
- `error_message` — may not exist  
- `worker_id` — may not exist
Checks `information_schema.columns` before each query.

## Verification
```bash
# Service status
systemctl status holehe-task-generator

# Pending tasks
psql -c "SELECT COUNT(*) FROM people.tasks WHERE task_type = 'holehe_enrich' AND status = 'pending';"

# Recent tasks by generator
psql -c "SELECT COUNT(*) FROM people.tasks WHERE task_type = 'holehe_enrich' AND source_group = 'holehe_task_generator' AND created_at > NOW() - INTERVAL '10 minutes';"

# Missing count
psql -c "SELECT COUNT(DISTINCT e.person_id) FROM people.emails e WHERE NOT EXISTS (SELECT 1 FROM people.tasks t WHERE t.person_id = e.person_id AND t.task_type = 'holehe_enrich' AND t.status IN ('pending','completed','in_progress')) AND e.email IS NOT NULL AND e.email != '';"
```

## Configuration
Environment variables (in systemd service):
- `PG_CONN` — PostgreSQL connection string
- `SLEEP_INTERVAL` — seconds between cycles (default 300)
- `BATCH_SIZE` — tasks per batch (default 500)
- `MAX_RETRIES` — max retry attempts for failed tasks (default 3)

## Logs
```bash
journalctl -u holehe-task-generator -f
```
Sample output:
```
Cycle start: missing=394019 failed=588
Retried 588 failed holehe tasks
Batch created 500 tasks (total this cycle: 500)
Batch created 500 tasks (total this cycle: 1000)
...
Cycle complete in 25.3s
Sleeping 300s...
```