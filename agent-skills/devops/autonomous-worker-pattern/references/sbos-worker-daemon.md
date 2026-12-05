# SBOS Worker Daemon — Reference Implementation (Sep 2026)

## Overview

Single-file Python daemon (`/home/successbrian/scripts/sbos_worker.py`) running as systemd service with `Restart=always`. Polls `successbrian_os.tasks` for pending work, executes tasks, updates status. Zero external dependencies beyond psycopg2.

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Single Python file + systemd | No framework boilerplate; survives gateway crashes independently |
| `Restart=always` + SIGTERM handler | 24/7 uptime; clean shutdown on `systemctl stop` |
| Poll interval: 30s, max 3 tasks/cycle | Balances responsiveness vs DB load |
| Derive worker_type from title keywords | Tasks table lacks worker_type column |
| Log to `public.system_operations_log` | Correct schema (not successbrian_os) |
| Use `task_notes` for results | Tasks table has `task_notes` + `completed_at`, no `result` column |

## Schema Alignment (Critical)

The `successbrian_os.tasks` table has these columns:
- `id`, `assigned_to`, `assigned_by`, `title`, `description`, `priority`, `status`
- `goal_id`, `project_id`, `target_date`, `original_date`, `gate_key`
- `progress_pct`, `estimated_hours`, `actual_hours`, `task_notes`
- `completed_at`, `created_at`, `updated_at`, `stale_flag`

**Missing columns (do NOT reference):**
- `worker_type` — derive from title keywords instead
- `started_at` — does not exist
- `result` — use `task_notes` for JSON result

The `public.system_operations_log` table has:
- `id`, `timestamp`, `subsystem`, `action_type`, `status`, `payload`, `llm_response`, `error_message`, `execution_time_ms`

**Missing columns (do NOT reference):**
- `worker_name` — use `subsystem`
- `level` — use `status`
- `message` — embed in `payload` JSON
- `created_at` — use `timestamp`

## Worker Loop Pattern

```python
POLL_INTERVAL = 30
MAX_TASKS_PER_CYCLE = 3

def poll_and_execute():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, title, description, priority, goal_id, project_id, assigned_to
        FROM successbrian_os.tasks
        WHERE status = 'pending'
        ORDER BY 
            CASE priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
            created_at ASC
        LIMIT %s
    """, (MAX_TASKS_PER_CYCLE,))
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    
    if not tasks:
        return 0
    
    executed = 0
    for task in tasks:
        if shutdown:
            break
        claimed = claim_task(task['id'])  # atomic UPDATE ... RETURNING
        if claimed:
            result, success = execute_task(dict(claimed))
            complete_task(claimed['id'], result, success)
            executed += 1
    return executed

def claim_task(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE successbrian_os.tasks
        SET status = 'in_progress', assigned_to = %s
        WHERE id = %s AND status = 'pending'
        RETURNING id, title, description, priority, goal_id, project_id
    """, (WORKER_NAME, task_id))
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row

def complete_task(task_id, result, success=True):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE successbrian_os.tasks
        SET status = %s, task_notes = %s, completed_at = NOW()
        WHERE id = %s
    """, ('completed' if success else 'failed', json.dumps(result), task_id))
    conn.commit()
    cur.close()
    conn.close()
```

## Systemd Service

```ini
# /etc/systemd/system/sbos-worker.service
[Unit]
Description=SBOS Worker Daemon
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
Group=successbrian
WorkingDirectory=/home/successbrian
Environment="SBOS_DB_DSN=host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432"
Environment=SBOS_WORKER_NAME=sbos-worker-1
ExecStart=/usr/bin/python3 /home/successbrian/scripts/sbos_worker.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

## Verification Results (Sep 13 2026)

- Service: `active (running)` since 08:07 CDT
- 44 tasks completed in 10 minutes
- 0 tasks pending (queue drained)
- All SQL schema references verified against live database
- Service restarts cleanly on config changes

## Pitfalls Encountered

1. **Wrong column assumptions** — Multiple iterations fixing `worker_type`, `started_at`, `result` column references that don't exist in the live schema
2. **Wrong log table schema** — `public.system_operations_log` has `subsystem/action_type/status/payload` not `worker_name/level/message/created_at`
3. **Environment variable parsing** — systemd requires quoted `Environment="KEY=value with spaces"` for multi-word values
4. **PgBouncer port 6432** — The process was trying to connect to PgBouncer (port 6432) instead of PostgreSQL (port 5432) due to environment variable leakage. Fixed by ensuring service file DSN uses port=5432 and restarting service.

## Related Files

- `/home/successbrian/scripts/sbos_worker.py` — Main daemon (248 lines)
- `/etc/systemd/system/sbos-worker.service` — Systemd unit
- Verification script: `/tmp/hermes-verify-sbos-worker.py`