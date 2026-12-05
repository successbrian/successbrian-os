# SBOS Email Centralization — Session 2026-09-01

**Date:** 2026-09-01  
**Trigger:** Brian demanded SBOS become central management for all email outreach — no independent monoliths doing wild things without SBOS knowing.

---

## Problem
- Multiple email senders running independently:
  - System cron: `/etc/cron.d/sbos-outreach-campaigns` (3 campaigns, all `draft`)
  - Hermes cron: `zoom-queue-processor` (`*/15 * * * *`) sending 8 zoom invites/day
  - Pipeline script: `/home/successbrian/pipeline/email-scheduler.py` (450 Edina invites/day, not scheduled)
  - No central registry, no single off switch

## Solution Built

### 1. New Tables in `successbrian_os` (created by schema `sbos_daily_eval_schema.sql`)
- `daily_goals` — 6 goals seeded (oliabo, gotbackup, dealsdesk, ts-leads, ght-buyers, cfcrm-trials)
- `daily_goal_status` — actuals per day, auto hit/miss
- `cron_jobs` — every job linked to goal_cluster, primary + fallback windows
- `cron_runs` — execution history with `produced_metric` JSONB
- `v_daily_goal_today` — view joining goals + today's status

### 2. Evaluator Script: `/home/successbrian/scripts/sbos_daily_eval.py`
- **Mode `evaluate`** (4pm CT): reads real DB sources for each goal, writes to `daily_goal_status`
- **Mode `watchdog`** (every 5 min via systemd timer): lists all registered cron_jobs + health
- **Sources verified:**
  - oliabo → `public.oliabo_pipelines.enrolled_at >= today`
  - gotbackup → `no_source_yet` (TODO)
  - dealsdesk → `public.flip_sales.profit sold_at >= today`
  - ts-leads/ght-buyers → `successbrian_os.outreach_sends.sent_at >= today` (proxy)
  - cfcrm-trials → `public.cfcrm_trials.started_at >= today`

### 3. Registered All Email Senders in `successbrian_os.cron_jobs`

| job_slug | name | status | goal_cluster |
|----------|------|--------|--------------|
| outreach-trafficstreemz-select | Outreach TS Select | active | ts-leads |
| outreach-trafficstreemz-send | Outreach TS Send | active | ts-leads |
| outreach-drjerry-select | Outreach DrJerry Select | active | ght-buyers |
| outreach-drjerry-send | Outreach DrJerry Send | active | ght-buyers |
| outreach-oliabo-select | Outreach Oliabo Select | active | oliabo |
| outreach-oliabo-send | Outreach Oliabo Send | active | oliabo |
| sbos-outreach-monitor | SBOS Outreach Monitor | active | all |
| zoom-queue-processor | Zoom Queue Processor (oliabo_zoom) | **paused** | oliabo |
| edina-email-scheduler | Edina Email Scheduler (email-scheduler.py) | **paused** | oliabo |

**Key:** All outreach jobs are `active` in SBOS but campaigns in `outreach.campaigns` are `draft` → **effectively idle**. Zoom + Edina schedulers are `paused` in SBOS.

### 4. 4pm Hermes Cron Job
- Job ID: `635152369be1`
- Schedule: `0 16 * * *`
- Runs `sbos_daily_eval.py evaluate`, delivers to `all`

### 5. 5-min Watchdog systemd Timer
- `/etc/systemd/system/sbos-watchdog.service` + `.timer`
- Runs `sbos_daily_eval.py watchdog` every 5 minutes
- Active, logging to systemd

---

## Verification Results
- 18/18 automated checks pass
- Schema tables created and seeded
- Evaluator dry-run prints all 6 goals with correct status (`not_started` before 4am)
- Live run writes 6 rows to `daily_goal_status`
- Watchdog lists all 13 registered jobs
- Zero emails sending (confirmed: `email_tracking` = 0 for oliabo_edina, 0 for outreach_sends, 8 for oliabo_zoom but now paused)

---

## Next Steps (Phase 2+)
1. **Master toggle** — single place to flip all email senders from `paused` → `active`
2. **Real GotBackup source** — wire actual signup tracking
3. **GHT conversion events** — replace outreach proxy with real purchase tracking
4. **4pm eval enrichment** — add blocker detection, auto-fallback firing
5. **Healthchecks.io** — deploy + ping all priority-1 jobs

---

## Files Changed
- `/home/successbrian/scripts/sbos_daily_eval_schema.sql`
- `/home/successbrian/scripts/sbos_daily_eval.py`
- `/etc/systemd/system/sbos-watchdog.service`
- `/etc/systemd/system/sbos-watchdog.timer`
- `successbrian_os.cron_jobs` (13 rows seeded/updated)
- `successbrian_os.daily_goals` (6 rows seeded)
- `successbrian_os.daily_goal_status` (6 rows written)