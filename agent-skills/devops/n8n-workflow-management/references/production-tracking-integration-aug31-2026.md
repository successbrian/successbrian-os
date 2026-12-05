# Production Tracking System → n8n Integration (Aug 31 2026)

**Context:** Discovered during deep-dive into Oliabo email outreach system. The production tracking system is a fully deployed, separate monitoring system (not sbos-autonomous-monitor) that tracks production-vs-target metrics with auto-reactions.

---

## Production Tracking System Overview

### Tables (ecosystem_central.public)
- `production_targets` — metric definitions, hourly/daily targets, goal wiring
- `production_hourly` — per-hour snapshots (bucket, value, attainment, alert status)
- `production_daily` — daily rollups with trend vs 3d/7d averages
- `production_alerts` — active alerts with severity, suggested_action, escalation state

### Scripts (`/home/successbrian/.hermes/scripts/`)
- `production_tracker.py` — hourly collection + daily rollup
  - `python3 production_tracker.py` — collect hourly
  - `production_tracker.py --daily --date today` — daily rollup
- `production_status.py` — agent query tool
  - `production_status.py` — all active goals summary
  - `production_status.py --goal 4` — specific goal with metrics + alerts
  - `production_status.py --alerts` — just active alerts
  - `production_status.py --json` — JSON output
- `production_reactions.py` — auto-fix engine
  - `production_reactions.py --dry-run` — what would fire
  - `production_reactions.py --fix-msv` — restart MSV workers
  - `production_reactions.py --fix-oliabo` — diagnose Oliabo scrapers
  - `production_reactions.py --fix-revenue` — diagnose revenue pipeline

### Cron Jobs (altair profile)
- `production-tracker-hourly` — `5 * * * *` — **NOT RUNNING** (last: None)
- `production-tracker-daily` — `0 1 * * *` — **NOT RUNNING** (last: None)
- `production-reactions` — `*/15 * * * *` — **RUNNING** (last: 2026-08-31 02:52:30)

---

## Current State (Aug 31 2026)

### 8 Active Alerts (7 CRITICAL, 1 WARNING)
| Pipeline | Metric | Current | Target | Severity |
|----------|--------|---------|--------|----------|
| oliabo_leads | leads_produced_hour | 0 | 45 | CRITICAL |
| oliabo_leads | leads_with_email_hour | 0 | 40 | CRITICAL |
| msv_pipeline | msv_lookup_throughput | 316 | 2708 | CRITICAL |
| revenue | revenue_hour | $0 | $6.85 | CRITICAL |
| revenue | revenue_day | $0 | $164 | CRITICAL |
| revenue | deals_sold_24h | 0 | 1 | CRITICAL |
| revenue | flips_day | 0 | 5 | CRITICAL |
| oliabo_leads | leads_total | 17,755 | 50,000 | WARNING |

### Root Causes
1. **DeepSeek kill-switch** — balance $1.38 < $3 floor → enrichment dead
2. **Email outreach broken** — `outreach_sender.py` exists but sends 0 emails
3. **No tracking on emails** — no open pixels, no link wrapping
4. **Oliabo scrapers not writing to `lead_scraper.oliabo_leads`** 
5. **Production tracker hourly cron NOT RUNNING**

---

## n8n Integration Plan

The production tracker is fully built and schema-ready — it just needs **real data**. The email outreach fix is the highest-leverage intervention because it directly addresses 2 alerts (`leads_with_email_hour`, `emails_sent_hour`) and enables engagement metrics.

### Recommended n8n Workflows

#### WF1: Daily Send Orchestrator
- **Schedule:** 06:00, 08:00, 10:00, 12:00 (per timezone bucket)
- **Logic:**
  - Query `ecosystem_central.outreach.queue` for due sends
  - Filter by lead timezone (state → tz mapping): only send 6am–2pm local
  - For each send: wrap links (`http://k11:8090/c/{rid}?url=...`), inject open pixel (`<img src="http://k11:8090/o/{rid}.gif">`)
  - Hand off to `outreach_sender.py` (or use n8n SMTP node with Gmail credentials)
  - Update `outreach_daily_metrics.sends`

#### WF2: Engagement Aggregator
- **Schedule:** every 15 minutes
- **Logic:**
  - Query `public.email_recipients` for new `opened_at` / `clicked_at` since last run
  - Fire `public.event_stream` events
  - Update `outreach_daily_metrics.opens` / `clicks`
  - Advance `funnel_entries` for Edina/Zoom leads

#### WF3: Event Registration Funnel
- **Trigger:** Webhook `POST /api/register` (from landing pages)
- **Logic:**
  - Receive RSVP for Edina/Zoom events
  - Insert into `funnel_entries` for the event's funnel
  - Fire `event_stream` event with type=`rsvp_confirmed`

#### WF4: Daily Goal Roll-up
- **Schedule:** 23:55 daily
- **Logic:**
  - Aggregate `outreach_daily_metrics` into `sbos_goals` fields:
    - `outreach_sent_total`, `outreach_opens_total`, `outreach_confirmed_total`
  - Post `velocity_events` for SBOS tracking

---

## Files to Modify

### Phase 1: Connect Tracking (1 day)
- `/home/successbrian/scripts/outreach_sender.py` — inject pixel + wrap links
- `/home/agents/workspace/tracking_service.py` — add unsubscribe endpoint

### Phase 2: Time-Zone Gating (0.5 day)
- `/home/successbrian/scripts/outreach_sender.py` — add tz filter (state → tz lookup)

### Phase 3: n8n Workflows (2 days)
- New n8n workflow JSONs for WF1-WF4
- Delete existing `Fresno Funnel` workflow (no Fresno event exists)

### Phase 4: Funnel Definitions (0.5 day)
- INSERT into `funnels`, `funnel_steps` for Edina + Zoom

### Phase 5: SBOS Goal Rollups (0.5 day)
- WF4 wired to update `sbos_goals` + `velocity_events`

---

## Verification Queries

After Phase 1:
```sql
SELECT count(*), count(opened_at), count(clicked_at)
FROM public.email_recipients 
WHERE created_at > NOW() - INTERVAL '24 hours';
-- Expect non-zero opens
```

After Phase 3:
```sql
SELECT * FROM outreach_daily_metrics
WHERE snapshot_date = CURRENT_DATE ORDER BY campaign_id;
-- Expect sends > 0, opens > 0, clicks > 0
```

After Phase 4:
```sql
SELECT f.funnel_name, count(fe.id) as entries
FROM funnels f LEFT JOIN funnel_entries fe ON fe.funnel_id = f.id
GROUP BY f.funnel_name;
-- Expect Edina + DrJerryZoom funnels showing entries
```

---

## Open Questions for Brian

1. **Send window default:** Is "6am–2pm" a hard rule, or do we have country overrides?
2. **Tracking domain:** Real DNS for open pixel/click redirect, or `http://k11:8090` directly? (k11 not routable from outside tailnet)
3. **Event landing pages:** Where do Edina/Zoom RSVPs come in? Existing forms or build new?
4. **Attendance check-in:** How do we know someone showed up? Zoom join log? Manual check-in?
5. **DrJerryZoom sender:** Same `oliabo.edina@gmail.com` or separate account?
6. **Existing email_recipients:** Start clean or backfill from 869K historical sends?
7. **Gmail limits:** 500/day regular, 2000/day Workspace. Are we hitting limits? Need second account?

---

## Decision Required

Brian — pick a path:

**A. Quick Connect (1 day):** Just inject tracking + add time-zone gating. No n8n. Get opens/clicks flowing.

**B. Full n8n Migration (5 days):** All 5 phases above. Edina + Zoom funnels in DB. Daily goal rollups.

**C. Hybrid (2-3 days):** Quick connect + Phases 3-4 (n8n workflows + funnel definitions). Skip Phase 5 for now.

---

## Related Skills
- `ecosystem-orchestration` — Production tracking system documented there (Aug 31 2026)
- `sbos-autonomous-monitor` — Separate monitor (agent health), not production-vs-target
- `outreach-tracking-architecture` — Email tracking service on port 8090