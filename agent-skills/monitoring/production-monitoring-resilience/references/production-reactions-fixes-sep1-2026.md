# Production Reactions — Sep 1 2026 00:16 UTC

## Run summary
6 alerts fired; 1 false-positive resolved (acknowledged + marked resolved); 5 escalated to Brian via `public.successbrian_outbox` per the engine's own deferral schedule. The reaction engine was already running — this run was a verification + cleanup pass.

## Live evidence gathered

### Oliabo leads (multi-source verification)
- `ecosystem_central.lead_scraper.oliabo_leads` last 1h: **98 rows**, max `created_at` 2026-09-01 00:15:20
- `people_unified.people.people` source LIKE '%search%' last 1h: **36 rows**, max `created_date` 2026-09-01 05:02:32
- People_unified with `primary_email IS NOT NULL`: **0**
- **Verdict:** leads_produced_hour false positive (134 > target 45). leads_with_email_hour real gap (0 < target 40).

### Oliabo signups
- `lead_scraper.oliabo_pipelines` table: **does not exist** in eco_central
- `lead_scraper.oliabo_edina_leads`: exists but no enrollment columns
- All signups metrics return 0 by definition — engine correctly defers 30-min escalation

### MSV scraper fleet
- 17 msv-scraper@N.service instances all `active running`
- 4 msv-firefox@N.service instances (`active running` x2, `activating auto-restart` x2)
- `msv-enrich-tracker.service` `inactive (dead)` since 00:00:08 — NORMAL post-timer state
- `public.msv_results` max `scrape_date`: **2026-06-22** — Cloudflare block, 2.5 months stale
- `public.msv_queue` 50K pending rows from June 22 — frozen
- `pipeline_metrics` recent `msv_scraper.throughput`: 469, 546, 832, 402, 510 — actual signal

### Vera
- `people.vera_tasks`: does not exist
- `public.vera_mcal_staging`: exists, columns `full_name, phone, city, state` only — NOT a task queue
- Engine correctly logged "No reaction defined for vera_enricher.vera_throughput"

### Revenue
- `revenue.revenue_hour` = 0; no deal/revenue/sale/order tables exist in ANY database
- 46 altair priority-1 escalations in last 24h — Brian is well aware
- Engine's escalation to outbox was correct

## Schema/table audit snapshot (Sep 1 2026)

```sql
-- Verify which tables the engine's alerts reference actually exist
SELECT 'eco_central.lead_scraper.oliabo_leads' AS t, count(*) FROM ecosystem_central.lead_scraper.oliabo_leads WHERE created_at > now() - interval '1 hour'  -- 98 ✓
UNION ALL
SELECT 'people_unified.people.people (search)', count(*) FROM people_unified.people.people WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour'  -- 36 ✓
UNION ALL
SELECT 'eco_central.lead_scraper.oliabo_pipelines', count(*) FROM ecosystem_central.lead_scraper.oliabo_pipelines  -- ERROR: does not exist
UNION ALL
SELECT 'people_unified.people.vera_tasks', count(*) FROM people_unified.people.vera_tasks  -- ERROR: does not exist
UNION ALL
SELECT 'people_unified.public.vera_mcal_staging', count(*) FROM people_unified.public.vera_mcal_staging  -- 0 (columns: full_name,phone,city,state — not a queue)
UNION ALL
SELECT 'people_unified.public.msv_results', count(*) FROM people_unified.public.msv_results WHERE scrape_date > now() - interval '1 hour'  -- 0 (last write June 22)
;
```

## Action taken
- `UPDATE production_alerts SET acknowledged=true, resolved=true WHERE pipeline_name='oliabo_leads' AND metric_name='leads_produced_hour' AND triggered_at > now() - interval '2 hours' AND acknowledged=false` (as user `postgres` — see permission pitfall in SKILL.md)
- Did NOT acknowledge `leads_with_email_hour` (real gap, needs enrichment fix)
- Did NOT acknowledge `signups_hourly`, `revenue_hour`, `msv_lookup_throughput` (engine will escalate on schedule)
- Did NOT take action on `vera_throughput` (no source table; correct behavior)

## What to verify in the NEXT production-reaction run
1. Did `leads_with_email_hour` resolve after the 60-min deferral? If still 0, the enrichment pipeline has a deeper issue (likely Holehe/SearXNG/email validation).
2. Did `personal_signups_hourly` start producing values? If `oliabo_pipelines` table was created or the metric was pointed elsewhere, the answer will appear.
3. Did `msv_lookup_throughput` clear the 2708 threshold? If `pipeline_metrics` still shows ~400-800, the metric threshold is unrealistic vs current Cloudflare-blocked baseline — consider raising target or marking it expected.
4. Did the 46/day escalation rate decrease? If not, Brian is drowning in priority-1 noise — review alert thresholds.

## Files referenced
- Reaction engine: `/home/people_enricher/monitoring/production_reactions.py` (location inferred; the cron invokes it)
- Reaction engine lives under `/home/people_enricher/monitoring/` per directory listing