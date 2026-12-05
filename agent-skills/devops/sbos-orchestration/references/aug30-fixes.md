# SBOS Health Fixes — Aug 30 2026

## 6 Issues Found & Fixed

| # | Issue | Fix | File |
|---|-------|-----|------|
| 1 | `create_tasks.py` wrote to wrong table (`public.tasks`) | Schema-qualified INSERT + correct columns | `scripts/financial/create_tasks.py` |
| 2 | DeepSeek 402 crashed every auto-huddle | `call_kilocode()` fallback added | `scripts/auto_huddle.py` |
| 3 | `auto_huddle` had no cron schedule | Huddle cron + task creation cron | Hermes cron jobs |
| 4 | `create_tasks` cron missing (last ran Aug 19) | Created job `3a969a4b5ee7` (every 4h) | Hermes cron |
| 5 | `auto_huddle` datetime deprecation warnings | `datetime.now().isoformat()` | `scripts/auto_huddle.py` |
| 6 | `meghan-alpha-kilocode` service had no API key | Added `KILOCODE_API_KEY` to service env | systemd service |
| **7** | **`create_tasks` uncapped loop — timed out every run** | **Added `MAX_TASKS_PER_RUN=100`, `MAX_PROJECTS_PER_RUN=50` + early break** | **`scripts/financial/create_tasks.py`** |

## Key Discovery: Two Task Tables

| Table | Writer | Reader | Status |
|-------|--------|--------|--------|
| `public.tasks` | `autonomous_huddle_executor`, various scripts | NONE — no dispatcher reads it | ZOMBIE — 3,987 rows, 10 in_progress forever |
| `successbrian_os.tasks` | `create_tasks.py` (FIXED) | `task-dispatcher.service` (PID 23033) | ACTIVE |

`public.tasks` is a zombie. `autonomous_huddle_executor` writes heartbeat tasks to it (`[Zero-auto] mavity-msv heartbeat`, etc.) but nothing ever picks them up. The tasks stay `in_progress` forever.

Detection:
```sql
-- Zombie table
SELECT status, COUNT(*) FROM public.tasks GROUP BY status;
-- in_progress tasks older than 1h are stuck
SELECT id, title, status, updated_at FROM public.tasks
WHERE status = 'in_progress' AND updated_at < NOW() - INTERVAL '1 hour';
```

## New Cron Jobs (Aug 30 2026)

| Job Name | Schedule | Job ID | Notes |
|----------|----------|--------|-------|
| SBOS Task Creation Cycle | Every 4h | `3a969a4b5ee7` | Runs `scripts/financial/create_tasks.py` |
| SBOS Auto-Huddle | Mon/Tue/Thu/Fri 8am & 11pm | `2891d11826b9` | Runs `scripts/auto_huddle.py` |

## Systemd Service Env Var Truncation Gotcha

When adding `Environment=KILOCODE_API_KEY=<value>` to a systemd service file that ALSO has `EnvironmentFile=<path>`:
- The `Environment=KILOCODE_API_KEY=` (empty value on same line) TAKES PRECEDENCE over the EnvironmentFile
- Even if EnvironmentFile has the real key, the empty `Environment=` line overrides it
- The process shows `KILOCODE_API_KEY=` with no value even though the file has it
- Fix: ensure the `Environment=KILOCODE_API_KEY=` line has the full value, or remove it and rely solely on EnvironmentFile
- The script reads key via `os.getenv("KILOCODE_API_KEY", "")` — if env var is empty string, auth.json fallback is tried

Verification:
```bash
# Check what the running process actually has
sudo cat /proc/$(pgrep -f meghan_alpha_kilocode)/environ | tr '\0' '\n' | grep KILOCODE
```

## Meghan-alpha-kilocode Service Config

Service: `/etc/systemd/system/meghan-alpha-kilocode.service`
Model (Aug 30): `minimax/minimax-m3:free`
Key source: `EnvironmentFile=/home/successbrian/.hermes/profiles/dealsdesk/.env`
Model override: `Environment=KILOCODE_MODEL=...` in service file

Note: the service description still says "KiloCode/Nemotron" in the unit name even though it now runs minimax-m3.
