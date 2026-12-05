# Production Reactions — Sep 1 2026 01:50 UTC

## Run summary
Pre-run script completed its full reaction cycle for 11 critical alerts. This run was a verification + timer-expired escalation pass. Root cause pattern identified: **31-day frozen deal pipeline** (since Aug 1) is the meta-cause behind all revenue/flip/deals_sold alerts.

## Live evidence gathered

### MSV scraper fleet — false-negative restart
- Reaction script's restart logic searched for process name `msv_lookup` → `pgrep` found nothing, reported "No msv_lookup process found"
- **Actual running processes:** `msv_scraper_firefox.py --id=N` (4), `msv_scraper.py --id=N` (7), `verified_msv_scraper.py --id=N` (8)
- All workers active; `pipeline_metrics.msv_scraper.throughput` recent values: 469, 546, 832, 402, 510
- **Verdict:** restart action was a false negative due to process-name mismatch. See pitfall: "pgrep pattern missed actual scraper processes" in SKILL.md — this is a new variant where the pattern used `msv_lookup` instead of the actual scraper binary names.

### Vera pipeline — queue generator not scheduled
- `vera_enricher.py` running (PID 28826) but `vera_queue_tasks.py` has **no cron entry, no systemd timer**
- `people.tasks.vera_enrich` shows 0 candidates ready for enrichment (688K tasks in terminal states, queue is drained)
- `people.vera_tasks` table does not exist in any database (verified Aug 31)
- **Verdict:** Vera throughput alert = 0 is correct/idle. Do NOT restart vera. The scheduling gap for `vera_queue_tasks.py` is a future improvement, not a current blocker.

### holehe_check taxonomy stale
- `people.tasks.task_type = 'holehe_check'` has 0 pending, 0 in_progress, last completed **2026-08-08 20:52** (24 days ago)
- Active `holehe_task_generator.py` creates `holehe_enrich` tasks (422K pending, 6411 completed in 24h)
- **Verdict:** `holehe_check` appears to be a deprecated task type. Monitoring queries that reference it will always return 0 — consider removing from reaction engine dashboards.

### Oliabo signups — timer-expired escalation
- `oliabo_signups.personal_signups_hourly` target 0.0417/hr (1/day). Actual: 0.0
- 30-min deferral expired at ~01:50 UTC
- Pipeline: 0 presented/followup, 0 enrollments in 7 days, `lead_scraper.oliabo_pipelines` table does not exist
- **Action:** Inserted priority-1 outbox escalation #39899: "TIMER EXPIRED: oliabo_signups.personal_signups_hourly — 30-min threshold exceeded"
- Root cause unchanged: no pipeline table to measure signups; this is a data-pipeline gap, not a monitoring bug.

### Deal pipeline frozen — consolidated meta-pattern
- Outbox entries #39814 + #39813 (priority 1, 01:38-01:39 UTC) document the root cause:
  - `dealsdesk.deal_pipeline` does not exist in any database
  - No `velocity_events` with `revenue_usd > 0` in last 30 days
  - MAX(`updated_at`) on deal tables = **2026-08-01 20:00** (31 days frozen)
  - DealsDesk agent running but stuck in rate-limit loop (0 eBay finds for 4+ hours)
- All revenue/flip/deals_sold alerts are downstream symptoms of this stall.

### Oliabo leads — false-positive resolution
- `leads_produced_hour` alert fired but multi-source check shows 134 leads/hr (98 legacy + 36 city-profile), well above target 45
- `leads_with_email_hour` = 0 is a real gap (needs email enrichment fix)
- `leads_produced_hour` should be acknowledged/resolved; `leads_with_email_hour` should remain unacknowledged

## Action taken
- Inserted timer-expired escalation for `oliabo_signups.personal_signups_hourly` (outbox #39899, priority 1)
- Verified MSV workers are running and processing (no restart needed)
- Confirmed Vera queue is correctly idle (0 candidates)
- Did NOT acknowledge any deferred alerts — engine will retry on next cron cycle

## Pending timers
| Alert | Timer | Expires |
|-------|-------|---------|
| oliabo_signups daily | 60 min | ~02:06 |
| oliabo_leads email enrichment | 60 min | ~02:06 |
| MSV throughput | 60 min | ~02:06 |
| oliabo_signups monthly | 120 min | ~03:06 |

## What to verify in the NEXT production-reaction run
1. Did `oliabo_signups.personal_signups_hourly` resolve? If `oliabo_pipelines` table was created or metric was repointed, values may appear.
2. Did `leads_with_email_hour` resolve after 60-min deferral? If still 0, enrichment pipeline needs attention (Holehe/SearXNG/email validation).
3. Did `revenue_hour` / `flips_day` / `deals_sold_24h` clear? Only possible if deal pipeline unfreezes — requires Brian decision on DealsDesk agent restart or eBay/proxy intervention.
4. Did MSV throughput improve? `pipeline_metrics` shows ~400-800/hr, well below target 2708. Threshold may be unrealistic for current Cloudflare-blocked baseline.

## Files referenced
- Reaction engine: `/home/people_enricher/monitoring/production_reactions.py`
- Outbox bridge: `pg_to_redis_outbox_bridge.py`
- Vera queue tool: `/home/people_enricher/scrapers/vera/vera_queue_tasks.py`
- MSV workers: `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`, `msv_scraper.py`, `verified_msv_scraper.py`
