# SBOS Work Queue Pattern

Architecture for background task processing in the SuccessBrianOS ecosystem.

## Components

| File | Purpose |
|------|---------|
| `successbrian_os.high_volume_work_queue` | Persistent task queue (id, task_type, description, status, assigned_to, created_at, started_at, completed_at, result) |
| `sbos_enqueue.py` | One-command helper: `python3 sbos_enqueue.py --task-type shell --description "echo hello"` |
| `sbos_worker.py` | Worker drains: `python3 sbos_worker.py` (one-shot) or `--loop --interval 30` |
| `sbos_snapshot.py` | State snapshot cron |
| `altair_intake.py` | Fast intake for Brian's spoken intent |

## Task Types

- **shell** - subprocess.run(description, shell=True) - description is a shell command
- **sql** - cur.execute(description) then fetch results as JSON - description is a SQL query
- **http** - curl -s --max-time 60 <url> - description is a URL
- **script** - subprocess.run(description, shell=True) - description is a script path

## Worker Flow

1. claim_items(): UPDATE status='processing' via FOR UPDATE SKIP LOCKED subquery
2. execute_task(): dispatch by task_type, capture stdout/stderr/result
3. UPDATE status='done'/'failed', set completed_at and result
4. conn.commit() after all items in cycle

## Key Schema Note

HWQ does NOT have a `priority` column. Ordering is by created_at ASC.
Task types observed in production: shell, sql, http.

## Concurrency

Workers use FOR UPDATE SKIP LOCKED so multiple workers can safely poll
the same table without conflicts or deadlocks.

## Worker Scoping

The worker passes conn as an explicit parameter to execute_task(),
NOT as a global. Mixing global conn with a parameter of the same name
causes shadowing bugs. See pitfall #12 in the parent skill.