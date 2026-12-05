# Autonomous Huddle Executor Deployment Fix — Aug 23, 2026

## Problem
The autonomous huddle executor was documented as "runs every 15 minutes via cron" but **no cron entry or systemd service was ever created**.

**Evidence:**
- Script existed at `/home/successbrian/scripts/autonomous_huddle_executor.py` and `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-monolith/references/autonomous_huddle_executor.py`
- First batch ran manually Aug 9 (05:46-05:49 CDT) — 8 huddles completed
- `next_run_at` set to Aug 14 00:16 but no executor running
- Zero autonomous huddles Aug 10-23

## Root Cause
Documentation ≠ Deployment. The skill references described the executor as running but no actual deployment existed.

## Fix Applied (Aug 23 2026)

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
- Service active and running
- All 8 scheduled huddles completed in ~10 minutes
- `next_run_at` updated correctly
- Knowledge Bridge notifications sent for each huddle

## Schedules Now Active
| Left Agent | Right Agent | Frequency | Next Run |
|------------|-------------|-----------|----------|
| enrichment-specialist | dealsdesk | 0 9 * * 1,2,4,5 | 04:49 daily (Crew 2 days) |
| enrichment-specialist | gotbackup | 0 9 * * 1,2,4,5 | 04:50 daily (Crew 2 days) |
| enrichment-specialist | real-estate-lead | 0 9 * * 1,2,4,5 | 04:50 daily (Crew 2 days) |
| enrichment-specialist | oliabo-lead | 0 9 * * 1,2,4,5 | 04:50 daily (Crew 2 days) |
| enrichment-specialist | onetrade | 0 9 * * 1,2,4,5 | 04:51 daily (Crew 2 days) |
| enrichment-specialist | lynked-up | 0 9 * * 1,2,4,5 | 04:51 daily (Crew 2 days) |
| meghan-alpha | altair | 0 8 * * 1 | Weekly Mon 22:56 |
| meghan-alpha | dealsdesk | 0 9 * * 3 | Weekly Wed 22:57 |

## Lessons
1. **Documentation ≠ Deployment** — Always verify deployment independently
2. **RealDictCursor returns strings** — Even for integer columns. Always cast when doing arithmetic
3. **Systemd > Cron for daemons** — Long-running process with sleep loop; systemd `Restart=always` handles crashes better
4. **Environment variables need quoting** — `Environment="PG_CONN=..."` with quotes in systemd unit file