# create_tasks Debug Log — Aug 30 2026

## The Problem

`create_tasks.py` was timing out every cron run. The cron fired but the script produced no output and exited 124 (timeout).

## Timeline

| Time | Event |
|------|-------|
| 09:35 | Cron fires, timeout 60s hits, script killed |
| 09:45 | Manual retry: same result |
| 09:45–10:05 | Background process hangs (PID 1860, python3, 78MB RAM, 0% CPU) |
| 10:05 | Kill the zombie process |
| 10:06 | `execute_code` runs same script — produces 584 tasks in 300s before alarm fires |
| 10:11 | Caps added, `timeout 120 /usr/bin/python3 create_tasks.py` → EXIT:0 in ~90s |

## Root Cause: Two Pythons

`terminal()` uses `/usr/bin/python3` (system Python 3.11.14). `execute_code` runs a sandboxed Python with a different environment. The script imports `psycopg2` fine in both, but the sandboxed version's error handling was different.

The actual bug was **uncapped loop** — no `break` after reaching any cap, so it processed all 1016 goals × multiple projects × hundreds of task inserts, each with a DB write + log call.

## Key Diagnostic: The Zombie Process

```
ps aux | grep create_tasks
success+  1860  3.6  0.0  77832 41740  ?  S  09:45  0:01 python3 -u scripts/financial/create_tasks.py
```

0% CPU but still running → **blocked on I/O or a lock**, not infinite loop. The script was making progress (confirmed by tasks #4402–#5074 in DB) but couldn't finish before the timeout.

## Key Diagnostic: strace Blocked

`strace -p <pid>` fails with `Operation not permitted` under the hermes gateway process tree. Use `/proc/<pid>/fd/` instead:

```bash
ls -la /proc/1860/fd/
# 0 -> /dev/null (stdin dead)
# 1 -> /tmp/create_tasks_output.txt
# 2 -> /tmp/create_tasks_output.txt
# 3 -> socket:[1131010858]  ← DB connection
# 4 -> /dev/urandom
# 5 -> socket:[1131197579]  ← DB connection
```

Only 2 sockets open → no external API calls, just DB.

## Key Diagnostic: Per-Section Timing

```python
# Staggered print flush to find which section hangs
print('1', flush=True)   # ← printed
# ... more sections ...
# Section that never printed = where it hangs
```

Found: all sections up to the main loop worked fine. The loop itself was the issue.

## Key Diagnostic: Background Process + Output Capture

Use `background=true` with output capture to a file:
```python
terminal(command="python3 -u scripts/financial/create_tasks.py > /tmp/out.txt 2>&1", background=True)
# Then poll: cat /tmp/out.txt
```

## The Fix

```python
MAX_TASKS_PER_RUN = 100
MAX_PROJECTS_PER_RUN = 50

projects_cap_reached = False
tasks_cap_reached = False

for goal in goals:
    if projects_cap_reached and tasks_cap_reached:
        break
    # ...
    for project in projects:
        if tasks_cap_reached:
            break
        if project["status"] == "active" and len(open_tasks) == 0:
            if tasks_created >= MAX_TASKS_PER_RUN:
                tasks_cap_reached = True
                break
            # create task...
```

## Result

| Metric | Before | After |
|--------|--------|-------|
| Tasks created per run | ~584 (partial, never finished) | 100 |
| Tasks skipped per run | 0 | 11 |
| Run time | >300s (killed) | ~90s |
| Cron timeout | 60s (too short) | 120s+ |
| Output file | empty (never flushed) | populated |

Outbox report confirmed:
```
📋 TASK CREATION CYCLE REPORT
Date: 2026-08-30
Goals reviewed: 1016
Projects created (orphan goals): 0
Tasks created: 100
Tasks skipped (already has coverage): 11
(caps: 100 tasks, 50 orphan projects per run)
```
