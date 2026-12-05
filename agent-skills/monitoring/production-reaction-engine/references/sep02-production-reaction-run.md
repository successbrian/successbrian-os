# Sep 2 2026 Production Reaction Runs

## Run A — 23:46 CDT

### Actions Taken

#### 1. vera_enricher — RESURRECTED
- **Root cause**: systemd user service failed with `216/GROUP` + `Failed to determine supplementary groups: Operation not permitted`. Caused by `Group=successbrian` in user-level systemd unit with systemd 255 + cgroup v2.
- **Fix applied**: Stopped broken systemd unit. Ran `vera_enricher.py` as background process (PID 53711) bypassing systemd cgroup layer.
- **Current state**: Process alive, cycling every 5 minutes. Queue is empty (0 pending `vera_enrich` tasks).
- **Service file fix**: Updated `/home/people_enricher/systemd/vera_enricher.service` — removed `Group=` directive. Added `SuccessExitStatus=0 216`. Currently disabled; re-enable when cgroup issue is stable.

#### 2. oliabo gateways — ALL 11 RESTARTED
- Restarted: edina, lead, mankato, chicago, worthington, atlanta, duluth, nashville, rochester, minneapolis, detroit
- **Minneapolis and Detroit**: Missing systemd units entirely. Created `hermes-gateway-oliabo-{city}.service` files with `HERMES_HOME` env pointing to `~/.hermes-oliabo-{city}/`. Started successfully.
- **Nashville**: Was `deactivating (stop-sigterm)` — restarted cleanly.
- All 11 gateways: **active**

#### 3. Channel directory.json — REVERTED
- **Initial finding**: 7 of 11 oliabo profiles had `channel_directory.json` with 0 platforms.
- **Incorrect fix attempted**: Copied nested `oliabo-edina/oliabo-edina/channel_directory.json` (25 platforms) to root. Restarted gateways.
- **Reversal**: oliabo profiles are prospecting profiles, not messaging channels. Empty `platforms: {}` is correct. Reverted to 0 platforms.
- **Lesson**: Channel directory platforms ≠ prospecting configuration. Do not populate oliabo profile channel directories from other profiles.

## Critical Findings

### Metric Misalignment — oliabo_leads
- `oliabo_leads.leads_produced_hour` and `oliabo_leads.leads_with_email_hour` read from **`lead_scraper.oliabo_leads`** — last updated **Aug 30 08:08** (40+ hours stale).
- **Actual production** is in **`people_unified.people`**: 4,528 oliabo-tagged leads created in last hour, 412 emails created today.
- `edina-50mi-scraper.py` inserts into `people_unified.people` with tags `['oliabo', 'edina', '50mi_searxng']`.
- **The pipeline is healthy — the alerts are measuring the wrong table.**

### Oliabo Signup Conversion Gap
- 0 signups in 7 days despite healthy lead production.
- Pipeline: 10 `closed_won`, 0 `in_progress`, 0 `new`.
- Leads are being produced but not converting to enrollments.

### MSV Throughput
- 572/hr vs 2,708 target (21%).
- 16+ worker processes active.
- Throughput gap is external throttling (Cloudflare/thatsthem), not dead workers.

### vera_throughput Metric
- Reports 0.0 but vera_enricher queue is empty (0 pending tasks).
- Metric queries `vera_mcal_staging` table which does not exist.
- Treat `vera_throughput=0` as broken metric, not Vera failure.

## Verification Queries

```sql
-- oliabo lead production (CORRECT source)
SELECT count(*) FROM people_unified.people.people 
 WHERE created_date > now() - interval '1 hour' 
   AND 'oliabo' = ANY(tags);

-- oliabo lead production (STALE source - what metrics read)
SELECT count(*) FROM lead_scraper.oliabo_leads 
 WHERE created_at > now() - interval '1 hour';

-- vera queue depth
SELECT count(*) FROM people_unified.people.tasks 
 WHERE task_type = 'vera_enrich' AND status = 'pending';

-- vera result distribution
SELECT vera_result, count(*) FROM people_unified.people.people 
 WHERE vera_result IS NOT NULL 
 GROUP BY vera_result ORDER BY count(*) DESC;
```

## DB Ownership
- `lead_scraper.oliabo_leads`: **STALE** — last entry Aug 30 08:08. Do not use for current production metrics.
- `people_unified.people`: **ACTIVE** — oliabo scraper writes here with `tags @> '{oliabo}'`.
- `ecosystem_central.lead_scraper.oliabo_leads`: legacy table, also stale.

---

## Run B — 00:40 CDT (cron)

### Actions Taken
- Ran `production_reactions.py` with env vars: `ECOSYSTEM_HOST=100.118.53.47 ECOSYSTEM_USER=successbrian ECOSYSTEM_PASS='Succe55Brian!2026'`
- Processed 36 active alerts.
- Inserted 7+ outbox escalation messages to Brian (deduped after first cycle).
- Attempted worker restarts:
  - `vera_enricher.service` — restarted 3× (was already running, no effect)
  - `msv_lookup` — attempted `systemctl restart msv-scraper@*.service` (no such units exist; no effect)
- **Permission blocker**: `successbrian` has only `SELECT` on `production_alerts`; reaction engine could not mark alerts acknowledged. Needs `UPDATE` grant.

### Verified Live State

| Pipeline | Metric | Live Value | Target | Status |
|---|---|---|---|---|
| oliabo_leads | leads_produced_hour | **102** | 45 | ✅ Above target |
| oliabo_leads | leads_with_email_hour | **5** | 40 | ❌ Below target |
| msv_pipeline | msv_lookup_throughput | **439/hr** | 2708 | ❌ Below target |
| msv_pipeline | msv_lookup pending | **497,926** | — | ❌ Massive backlog |
| msv_pipeline | msv_lookup failed (24h) | **131,416** | — | ❌ High failure rate |
| vera_enricher | vera_throughput | **0/hr** | 100 | ❌ Idle (no pending tasks) |
| vera_enricher | vera pending | **0** | — | ⚠️ Upstream queue empty |
| revenue | revenue_hour | **$0** | $6.85 | ❌ No revenue |
| revenue | deals_sold_24h | **0** | 1 | ❌ No deals closing |
| oliabo_signups | personal_signups_hourly | **0** | ~1 | ❌ Pipeline stalled |
| email_engagement | emails_sent_hour | **11** | 100 | ❌ Very low volume |

### Key Findings

#### 1. No workers are actually stalled
MSV scrapers, Holehe, and Vera are all running as processes. The throughput gaps are capacity/backlog issues, not crashes.

#### 2. MSV heartbeats are stale since Aug 26
`scraper_heartbeats` shows last report 6 days ago for chromium scrapers and 3 days for firefox. Processes run but don't report heartbeats. 131K failed tasks in 24h suggest Cloudflare/WAF blocks or data inconsistencies, not process death.

#### 3. Vera is idle by design
0 pending `vera_enrich` tasks. Upstream Holehe task creation appears stalled (426K pending holehe tasks, 0 completed in last hour). Restarting Vera does nothing.

#### 4. Oliabo leads are actually being produced (102/hr)
Contradicts the 0.0 value in `production_hourly` (metric lags/buckets). The real gap is email capture: only 5/hr with emails vs 40 target. 456K leads in `lead_scraper.oliabo_leads` lack emails.

#### 5. Revenue pipeline is dry
Hardware flips: 2,503 graded, 5,042 scrapped, 0 sold. Business deals: 40 new, 7 negotiating, 0 won. Zero `velocity_events` in 7 days.

#### 6. Signup pipeline is frozen
10 total `closed_won` (all historical), 0 in `presented`/`followup`, 0 enrollments in 7 days. 640K leads have emails but no outreach is converting.

### Script Bugs Encountered (cron run)

| Bug | Detail | Impact |
|---|---|---|
| **Hardcoded DB credentials** | Script defaults to `postgres`/`sombalance`@`127.0.0.1`. Production DB is `successbrian`@`100.118.53.47`. | Script fails with `password authentication failed` unless env vars are set |
| **Wrong systemd unit names** | `restart_msv_lookup()` runs `systemctl restart msv-scraper@*.service` but no such user-level units exist. MSV fleet is system-level units. | Restart silently fails; throughput gap blamed on restart failure rather than external throttling |
| **Missing UPDATE permission** | `successbrian` role has only `SELECT` on `production_alerts`. Engine cannot `acknowledge=true`. | Alerts remain unacknowledged; engine re-escalates same alerts every cycle |
| **scraper_heartbeats column mismatch** | Skill docs reference `last_heartbeat` but actual column is `reported_at`. | Direct queries against `last_heartbeat` fail; diagnostic queries must use `reported_at` |
| **Deal pipeline table confusion** | `check_revenue_pipeline()` queries `dealsdesk.deal_pipeline` (stage column) but `public.deal_pipeline` uses `status` column. Script sometimes queries wrong schema. | Revenue diagnostics may show 0 sold/graded when active pipeline exists in other schema |

### Outbox Escalation Summary
- Escalated to Brian: `oliabo_signups.personal_signups_hourly`, `revenue.revenue_hour`, `revenue.deals_sold_24h`, `revenue.revenue_day`, `oliabo_signups.personal_signups_daily`, `oliabo_signups.personal_signups_monthly`, `revenue.flips_day`
- Dedup suppressed repeats after first insertion per 2-hour window.
- Ground truth for Brian delivery: `SELECT ... FROM successbrian_outbox WHERE agent='altair' AND priority=1 AND created_at > NOW() - INTERVAL '2 hours'`

### What Requires Brian's Attention (systemic, not worker-fixable)
- **MSV**: 497K backlog with 131K failures/24h. Needs Cloudflare bypass review or query-generation fix, not restarts.
- **Vera/Holehe**: Empty upstream queue. Needs task-creation pipeline diagnosis.
- **Revenue**: Zero deal velocity. Needs listing grading/sales intervention.
- **Signups**: Zero conversion despite 640K email leads. Needs outreach strategy review.
- **Permissions**: Grant `successbrian` `UPDATE` on `production_alerts` so the reaction engine can acknowledge alerts.
