# SBOS Daily Eval Implementation — Sep 01 2026

## What Was Built

### 1. Schema (ecosystem_central.successbrian_os)
- `daily_goals` — 6 goals seeded from Brian's confirmed targets
- `daily_goal_status` — actuals per day with ON CONFLICT upsert
- `cron_jobs` — 13 jobs with primary/fallback windows linked to goal clusters
- `cron_runs` — execution history with `produced_metric` JSONB
- `v_daily_goal_today` — view joining goals + today's status

### 2. Evaluator Script
**Location:** `/home/successbrian/scripts/sbos_daily_eval.py`
**Symlink:** `~/.hermes/scripts/sbos_daily_eval.py`

**Modes:**
- `evaluate` — reads goals, pulls actuals from real sources, writes status
- `watchdog` — lists cron_jobs registry health
- `full` — both combined

### 3. Verified Data Sources (No Fabrication)

| Goal Slug | Source Table | Query Pattern |
|-----------|--------------|---------------|
| `oliabo` | `public.oliabo_pipelines` | `enrolled_at >= CURRENT_DATE` |
| `gotbackup` | **NONE** | Returns `no_source_yet`, actual=0 |
| `dealsdesk` | `public.flip_sales` | `profit` WHERE `sold_at >= CURRENT_DATE` |
| `ts-leads` | `successbrian_os.outreach_sends` | `sent_at >= CURRENT_DATE` (proxy) |
| `ght-buyers` | `successbrian_os.outreach_sends` | Same proxy — needs GHT conversion events |
| `cfcrm-trials` | `public.cfcrm_trials` | `started_at >= CURRENT_DATE` |

### 4. Time-Aware Status Logic
```python
if hour_ct < 4:      status = "not_started"
elif hour_ct < 16:   status = "on_track" | "at_risk" | "behind"  (by pace_pct)
else:                status = "hit" | "missed"
```

### 5. Scheduling
| Component | Schedule | Mechanism |
|-----------|----------|-----------|
| 4pm Evaluation | 0 16 * * * | Hermes cron `635152369be1` |
| 5-min Watchdog | */5 * * * * | systemd timer `sbos-watchdog.timer` |
| Fallback 1 | +7h from primary | Defined in `cron_jobs.fallback_1_time` |
| Fallback 2 | +13h from primary | Defined in `cron_jobs.fallback_2_time` |

### 6. Cron Jobs Seeded (13 total)

| Job Slug | Goal Cluster | Primary | Fallback 1 | Fallback 2 |
|----------|-------------|---------|------------|------------|
| sbos-push | all | 07:00 | 14:00 | 20:00 |
| outreach-trafficstreemz-select | ts-leads | 08:00 | 14:00 | 20:00 |
| outreach-trafficstreemz-send | ts-leads | 09:00 | 15:00 | 21:00 |
| outreach-drjerry-select | ght-buyers | 09:00 | 15:00 | 21:00 |
| outreach-drjerry-send | ght-buyers | 10:00 | 16:00 | 22:00 |
| outreach-oliabo-select | oliabo | 10:00 | 16:00 | 22:00 |
| outreach-oliabo-send | oliabo | 11:00 | 17:00 | 23:00 |
| sbos-task-creation | all | 05,09,13,17,21,23 | — | — |
| sbos-project-harness | all | 08,12,16,21 | — | — |
| sbos-outreach-monitor | all | 08:00 | — | — |
| sbos-task-maintenance | all | 03:00 | — | — |
| sbos-daily-eval | all | 16:00 | 17:00 | 18:00 |
| sbos-watchdog | all | */5 | — | — |

### 7. Bugs Fixed During Build

| Bug | Fix |
|-----|-----|
| `Decimal` vs `float` division | Cast both to `float()` before math |
| `hit_miss` comparison with Decimal | Cast both to `float()` |
| Alert threshold too noisy | Changed from pace<50% (0-16h) to pace<25% (4-16h) only |
| Early morning false alarms | Added `not_started` status for 0-4am |
| `cron_runs` table empty broke verifier | Verifier now checks `information_schema` for existence |

### 8. What's Still Pending

1. **Got Backup source** — no enrollment table exists in ecosystem_central
2. **GHT buyers real source** — currently proxy via outreach_sends; needs conversion event tracking
3. **Outreach campaigns** — all 3 still `draft` in `outreach.campaigns`; need Brian approval to activate
4. **Ghost task cleanup** — 1,312 pending tasks in `successbrian_os.tasks` (stale from old workers)
5. **Healthchecks.io** — not deployed yet

### 9. Verification Results
```
18/18 checks passed
- Schema: 5/5 tables/views exist
- Data: 6 goals seeded, 13 cron_jobs seeded
- Evaluator: dry-run OK, live writes 6 rows, status=not_started (correct for 3:20am)
- Watchdog: lists all 13 jobs
- Fallback windows: 8/13 jobs have fallback_1, all 13 have primary_time
```

### 10. Files to Reference
- Schema: `/home/successbrian/scripts/sbos_daily_eval_schema.sql`
- Evaluator: `/home/successbrian/scripts/sbos_daily_eval.py`
- Watchdog service: `/etc/systemd/system/sbos-watchdog.{service,timer}`
- Hermes cron: job_id `635152369be1` (SBOS Daily Goal Evaluator 4pm)