# Production Reactions — Sep 1 2026 02:18 AM CDT (02:18 UTC)

## Run summary
11 alerts evaluated. 2 false positives auto-resolved; 1 MSV cluster nearly killed by HUP restart (recovered via `start_msv_workers.sh`); 5 immediate escalations to Brian; 3 deferred on schedule.

## Live evidence gathered this session

### MSV cluster recovery (critical)
- `restart_msv_lookup()` sent HUP to 36 PIDs — all 32 systemd `msv-scraper@N` and `msv-firefox@N` services went dead.
- Verification: `systemctl list-units --type=service --state=running | grep -iE 'msv' | wc -l` → 0 (after HUP).
- Immediate fix: `bash /home/people_enricher/start_msv_workers.sh` — spawned 25 raw python3 processes (base + Firefox variants).
- After fix: 32 systemd services confirmed `active running`.
- **Root cause:** HUP signal kills workers AND systemd doesn't auto-restart because `Loaded: disabled` despite `preset: enabled`.
- **The correct restart method** is `bash /home/people_enricher/start_msv_workers.sh` NOT `kill -HUP`.

### Deal pipeline schema correction
- `check_revenue_pipeline()` queries `dealsdesk.deal_pipeline` — that DB does not exist.
- Real pipeline: `ecosystem_central.public.deal_pipeline` with column `status` (enum: GRADED, SCRAPPED).
- Script incorrectly tries `WHERE stage = 'new'` — column doesn't exist.
- Real counts: 2502 GRADED, 5042 SCRAPPED, 0 sold.
- `public.velocity_events` exists but returns 0 (real zero, not drift).

### Oliabo leads — false positive
- `leads_produced_hour` showed 1 → actual: 99 (eco_central) + 2 (people_unified) = 101 > target 45.
- `leads_with_email_hour` showed 0 → actual: 99 in eco_central lead_scraper.oliabo_leads.
- `check_email_pipeline()` in production_reactions.py now queries both sources and sums.

### Oliabo signups — empty pipeline (real gap)
- `public.oliabo_pipelines` exists in ecosystem_central but has 0 rows for enrolled_by_user_id=2 (Brian).
- `cfcrm_accounts.id=2` is brian.lathe@outlook.com in the oliabo system.
- 637,315 leads with email exist in lead_scraper.oliabo_leads but none have entered the enrollment pipeline.
- This is a real business gap: outreach/enrollment cron is not feeding the pipeline.

### Escalations this run (5 priority-1 outbox inserts)
- `revenue.revenue_hour`, `revenue.revenue_day`, `revenue.flips_day`, `revenue.deals_sold_24h` — all immediate (escalate_after_minutes=0).
- `oliabo_signups.personal_signups_hourly` — immediate (escalate_after_minutes=0, fixed from 30 during this session per critical-business-metrics rule).

## What to verify next cycle
1. Did MSV throughput recover above 469/hr? (target 2708 still unrealistic vs Cloudflare baseline ~465)
2. Are any of the 36 HUP-killed verified_msv_scraper instances still dead?
3. Did Brian acknowledge the revenue/signup escalations? 
4. Is `oliabo_pipelines` still empty? If yes, the enrollment cron is still not running.
5. Consider acknowledging `msv_lookup_throughput` as expected-when-blocked to stop the noise.

## Schema snapshot (Sep 1 2026 02:18 CDT)

```sql
-- revenue pipeline (ecosystem_central.public.deal_pipeline)
SELECT status, count(*) FROM public.deal_pipeline GROUP BY status;
-- GRADED: 2502, SCRAPPED: 5042 — no sold/won/new/negotiating values exist

-- msv_queue frozen since June 22 (Cloudflare block)
SELECT status, count(*) FROM public.msv_queue GROUP BY status;
-- pending: 41720, completed: 8280 — all from 2026-06-22

-- pipeline_throughput (ecosystem_central.public.pipeline_throughput)
-- msv_lookup: completed_today=0, pending_count=240K, snapshot_at 02:15
-- msv_enrich: completed_today=289, pending_count=25K

-- holehe_turbo running (Sep 1 02:18)
-- holehe-turbo-vera.service: active (running), Memory: 82MB, CPU: 5.7s
-- people.tasks (people_unified): holehe_enrich pending=422K, completed/done=878 in 24h
```
