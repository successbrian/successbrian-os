# Autonomous Huddle Executor Fix — Aug 23, 2026

## Problem
The autonomous huddle executor (`autonomous_huddle_executor.py`) was designed to run as a continuous daemon checking `autonomous_huddle_schedule` every 60 seconds and running due huddles. However, **no systemd service was ever created** to run it.

**Evidence:**
- Script existed at `/home/successbrian/scripts/autonomous_huddle_executor.py` and `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-monolith/references/autonomous_huddle_executor.py`
- First batch ran manually Aug 9 (05:46-05:49 CDT) — 8 huddles completed, 8 goals + 16 projects + 16 tasks created
- `next_run_at` in `autonomous_huddle_schedule` was set to Aug 14 00:16 (UTC) but no executor was running to pick them up
- Zero autonomous huddles Aug 10-23 until service deployed

## Root Cause
The executor was documented in skills (ecosystem-orchestration references) as "runs every 15 minutes via cron" but the cron entry was never added to system crontab, and the systemd service was never created.

## Fix Applied

### 1. Created Systemd Service
```ini
# /etc/systemd/system/autonomous-huddle-executor.service
[Unit]
Description=Autonomous Huddle Executor — Runs cross-VP huddles every 60s
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python /home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-monolith/references/autonomous_huddle_executor.py
Restart=always
RestartSec=10
Environment="PG_CONN=host=/var/run/postgresql dbname=people_unified user=successbrian password=Succe55Brian!2026"
Environment="EC_CONN=host=localhost dbname=ecosystem_central user=successbrian password=Succe55Brian!2026"
Environment="A2A_HUB=http://100.118.196.66:18087/"
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### 2. Fixed RealDictCursor Integer Bug
The script used `RealDictCursor` which returns ALL column values as strings. Integer columns like `max_rounds` came back as `"3"` (string), causing:
```
TypeError: can only concatenate str (not "int") to str
```
at `range(1, max_rounds + 1)`.

**Fix in `run_due_huddles()`:**
```python
with conn.cursor(cursor_factory=RealDictCursor) as cur:
    # ... fetch schedules ...
    for sched in schedules:
        sched_id = sched["id"]
        left = sched["left_agent"]
        right = sched["right_agent"]
        focus = sched["focus_template"]
        left_goal = sched["left_goal_template"]
        right_goal = sched["right_goal_template"]
        max_rounds = int(sched["max_rounds"]) if sched["max_rounds"] else 3
```

### 3. Verified Deployment
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now autonomous-huddle-executor
```

**Results:**
- Service active and running (PID 42600)
- All 8 scheduled huddles completed in ~10 minutes (22:49-22:57 CDT Aug 23)
- `next_run_at` updated to 6 hours ahead for enrichment-specialist huddles, 24 hours ahead for meghan-alpha huddles
- Knowledge Bridge notifications sent for each huddle start/complete

## Schedules Now Active
| Left Agent | Right Agent | Frequency | Next Run |
|------------|-------------|-----------|----------|
| enrichment-specialist | dealsdesk | 0 9 * * 1,2,4,5 | 2026-08-24 04:49:50 |
| enrichment-specialist | gotbackup | 0 9 * * 1,2,4,5 | 2026-08-24 04:50:09 |
| enrichment-specialist | real-estate-lead | 0 9 * * 1,2,4,5 | 2026-08-24 04:50:28 |
| enrichment-specialist | oliabo-lead | 0 9 * * 1,2,4,5 | 2026-08-24 04:50:47 |
| enrichment-specialist | onetrade | 0 9 * * 1,2,4,5 | 2026-08-24 04:51:06 |
| enrichment-specialist | lynked-up | 0 9 * * 1,2,4,5 | 2026-08-24 04:51:25 |
| meghan-alpha | altair | 0 8 * * 1 | 2026-08-24 22:56:50 |
| meghan-alpha | dealsdesk | 0 9 * * 3 | 2026-08-24 22:57:09 |

## Lessons
1. **Documentation ≠ Deployment** — Skills documented the executor as "running via cron every 15 min" but no cron/systemd existed. Always verify deployment independently.
2. **RealDictCursor returns strings** — Even for integer columns. Always cast when doing arithmetic.
3. **Systemd > Cron for daemons** — The executor is a long-running process with 60s sleep loop; systemd `Restart=always` handles crashes better than cron.
4. **Environment variables need quoting** — `Environment="PG_CONN=..."` with quotes in systemd unit file prevents parsing issues with special chars in passwords.

## Verification Commands
```bash
# Service running
systemctl is-active autonomous-huddle-executor

# Recent sessions
psql -c "SELECT * FROM public.huddle_sessions WHERE initiated_by='autonomous' AND started_at > NOW() - INTERVAL '1 hour' ORDER BY started_at;"

# Schedules updated
psql -c "SELECT id, left_agent, right_agent, last_run_at, next_run_at FROM public.autonomous_huddle_schedule WHERE enabled=true;"

# Knowledge Bridge notifications
psql -c "SELECT * FROM altair.knowledge_bridge WHERE sender='huddle-system' AND created_at > NOW() - INTERVAL '1 hour' ORDER BY created_at;"
```