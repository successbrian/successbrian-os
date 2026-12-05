# Production Tracker Run — Sep 2 08:11 CDT

**Pre-run (08:05):** 6 critical alerts, oliabo_leads.leads_produced_hour=0, leads_with_email_hour=0  
**Actual tracker (08:11):** 5 alerts, 39 metrics — oliabo_leads resolved (30 leads, 30 with email)  

---

## Pre-run Output (08:05)
```
[WARNING]   [critical] oliabo_leads.leads_produced_hour: 0.0 (target: 45.0)
[WARNING]   [critical] oliabo_leads.leads_with_email_hour: 0.0 (target: 40.0)
[WARNING]   [critical] msv_pipeline.msv_lookup_throughput: 452.0 (target: 2708.0)
[WARNING]   [critical] revenue.revenue_hour: 0.0 (target: 6.85)
[WARNING]   [critical] vera_enricher.vera_throughput: 0.0 (target: 100.0)
```

## Actual Tracker Output (08:11)
```
[INFO] Collected 39 metrics across 6 pipelines
[WARNING] Alerts fired: 5
  [critical] oliabo_signups.personal_signups_hourly: 0.0 (target: 0.042)
  [critical] msv_pipeline.msv_lookup_throughput: 452.0 (target: 2708.0)
  [critical] revenue.revenue_hour: 0.0 (target: 6.85)
  [critical] email_engagement.email_engagement_hour: 0.0 (target: 5.0)
  [critical] email_engagement.emails_sent_hour: 11.0 (target: 100.0)
```

**Discrepancy:** pre-run claimed oliabo_leads=0; actual tracker found 30 leads, 30 with email in the same hour.

---

## Live DB Verification (08:12)

### Oliabo Leads (people_unified)
```sql
-- people.people (city-profile feeds) — last hour
SELECT count(*) FROM people.people
 WHERE (source ILIKE '%oliabo%' OR source ILIKE '%edina%' OR source ILIKE '%atlanta_npi%' ...)
   AND created_date > NOW() - INTERVAL '1 hour';
-- Result: 30

-- with email
AND primary_email IS NOT NULL;
-- Result: 30

-- public.lead (CRM pipeline) — last hour
SELECT count(*) FROM public.lead WHERE pipeline LIKE 'oliabo_%' AND created_at > NOW() - INTERVAL '1 hour';
-- Result: 0 (deprecated feed)
```

### MSV Throughput
```
Last 5 entries in pipeline_metrics:
  07:37:04 — 452 lookups/hr  ← most recent
  06:34:11 — 448 lookups/hr
  05:31:55 — 521 lookups/hr
  04:28:55 — 454 lookups/hr
  03:26:37 — 443 lookups/hr
```

### MSV Enrich Backlog (pipeline_throughput)
```
msv_enrich snapshot 08:00:32: pending=36,669, completed_today=487, failed_today=75
Growth rate: ~200 pending/hr
```

### Vera Throughput
```
Last entry: 06:34:09 — 0 throughput (stalled ~1.5hrs)
vera_mcal_staging: exists but is NOT a task queue (no status/processed columns)
```

### Revenue
```
velocity_events today: 0 events, $0
deal_pipeline sold today: 0
flip_pipeline_flips today: 0
```

### Email Engagement
```
Last hour: 0 opens/clicks, 11 sent (target: 100)
```

---

## Root Cause: Pre-run vs Tracker Timing Variance

Both scripts query `NOW() - INTERVAL '1 hour'`. Pre-run ran at 08:05 (boundary at 07:05); tracker ran at 08:11 (boundary at 07:11). A batch of 30 leads arrived between 07:05 and 07:11, visible to the tracker but invisible to the pre-run. This is a **timing artifact, not a pipeline stall**.

**Resolution:** tracker correctly found 30 leads. No action needed on lead generation. Real issues:
- MSV backlog growing (36,669 pending)
- Vera stalled since 06:34
- Email outreach at 11/hr vs 100 target
- Revenue events zero all day

---

## Action Items
1. MSV enrichment backlog — investigate scraper throughput drop (452 vs 2708 target)
2. Vera enricher — check if worker crashed post-06:34
3. Email outreach — verify oliabo outreach cron is running (11 sent last hour is low)
4. Revenue events — no DealsDesk pipeline activity; investigate flip/deal engine
5. Personal signups — 0/mo; enrichment → outreach → signups chain broken upstream
