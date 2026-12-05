# SBOS Email Outreach Control Center — Sep 1, 2026

Built in one session: Brian wanted SBOS to be the single central management layer for ALL email outreach — no more individual monoliths sending without SBOS knowing.

## What Was Built

```
successbrian_os.sbos_control
  ├── master_outreach_enabled           ← global kill switch
  ├── campaign_outreach_trafficstreemz
  ├── campaign_outreach_drjerry
  ├── campaign_outreach_oliabo_edina
  ├── campaign_zoom_invites
  └── campaign_edina_scheduler
```

Two-tier enforcement:
- **Master OFF** → ALL outreach blocked regardless of campaign switch
- **Campaign OFF** → that specific campaign blocked even if master is ON

Registered in `successbrian_os.cron_jobs` (15 jobs total):
- 6 outreach cron jobs (TS, DrJerry, Oliabo select+send each)
- zoom-queue-processor (paused)
- edina-email-scheduler (paused)
- SBOS infrastructure jobs (eval, push, watchdog, maintenance, project harness, etc.)

## Dashboard

`/home/successbrian/scripts/sbos_dashboard.py` — FastAPI on port 8092

```
GET /              → HTML dashboard (dark theme, HTMX)
POST /toggle       → flip sbos_control key (master or campaign)
POST /toggle-cron  → pause/resume cron_jobs row
POST /toggle-campaign → activate/pause outreach.campaigns row
GET /api/refresh   → JSON state for programmatic consumers
```

**Architecture choice:** Bilingual string-return (build HTML as an f-string in Python, return `HTMLResponse`). No Jinja2 templates, no separate .html files. Simpler than full PWA but requires careful string construction.

**Why HTMX:** Lightweight interactivity — badge toggles via `hx-post` swap the badge element in-place, no full page reload, no JS framework.

## Watchdog Integration

`sbos_daily_eval.py watchdog` reads the master + campaign switches and marks jobs as `blocked` in its output:

```
  MASTER: OFF  (master_outreach_enabled)
  outreach-oliabo-send  active  [ON] 🚫 BLOCKED
```

The watchdog runs every 5 min and reports to DB + logs.

## Critical Gap (Not Yet Wired)

The actual sender scripts (`outreach_sender.py`, `email-scheduler.py`, `zoom_queue_processor.py`) do NOT yet check `sbos_control.master_outreach_enabled` before sending. They only check `outreach.campaigns.status`.

**Next step:** Modify each sender script to:
1. Query `successbrian_os.sbos_control` for `master_outreach_enabled` — if `false`, log and exit silently
2. Query the campaign switch for its campaign — if `false`, log and exit
3. Only proceed to send if both master AND campaign are `true`

Without this wiring, the dashboard only provides visibility — not enforcement.

## Files

| File | Purpose |
|------|---------|
| `/home/successbrian/scripts/sbos_dashboard.py` | FastAPI dashboard app |
| `/home/successbrian/scripts/sbos_daily_eval.py` | Watchdog (5min) + 4pm eval |
| `/home/successbrian/scripts/sbos_daily_eval_schema.sql` | Schema |

## Verification

```bash
# Dashboard running?
curl -s -o /dev/null -w "%{http_code}" http://localhost:8092/

# Toggle master switch via API
curl -X POST -d "key=master_outreach_enabled&value=true" http://localhost:8092/toggle

# Check switch values
curl -s http://localhost:8092/api/refresh | jq .controls

# Watchdog blocking report
/usr/bin/python3 /home/successbrian/scripts/sbos_daily_eval.py watchdog
```

## Key DB Queries

```sql
-- Current switch values
SELECT key, value FROM successbrian_os.sbos_control
WHERE key LIKE 'master_%' OR key LIKE 'campaign_%';

-- All cron jobs with their campaign switch state
SELECT c.job_slug, c.status, s.value AS campaign_switch,
       CASE WHEN s.value != 'true' OR m.value != 'true' THEN 'blocked' END AS blocked
FROM successbrian_os.cron_jobs c
JOIN successbrian_os.sbos_control s ON s.key = 'campaign_' || c.goal_cluster
JOIN successbrian_os.sbos_control m ON m.key = 'master_outreach_enabled'
WHERE c.goal_cluster IN ('oliabo', 'ts-leads', 'ght-buyers');
```