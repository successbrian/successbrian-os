# Production Tracking System Integration (Aug 31 2026)

**Important:** This is a **SEPARATE system** from the SBOS Autonomous Monitor (this skill). Do not conflate them.

---

## Two Different Production Monitoring Systems

### 1. SBOS Autonomous Monitor (this skill)
- **File:** `/home/successbrian/sbos_monitor.py`
- **Service:** `sbos-monitor.service` (systemd, every 5 min)
- **Focus:** Agent/scraper/infrastructure health
- **Health checks:** database, free_llm_router, msv_production, scraper_health, verified_quality, chromium_contribution
- **Auto-fixes:** restart services, reset stuck tasks, reseed tasks
- **DB:** `altair.system_health_checks`

### 2. Production Tracking System (NEW — Aug 31 2026)
- **Files:** `/home/successbrian/.hermes/scripts/production_tracker.py`, `production_reactions.py`, `production_status.py`
- **Cron:** altair profile (3 jobs: hourly, daily, reactions)
- **Focus:** **Production vs target metrics** — leads/hr, emails/hr, revenue/hr with goal wiring
- **Tables:** `production_targets`, `production_hourly`, `production_daily`, `production_alerts` (in `ecosystem_central.public`)
- **Auto-fixes:** restart MSV workers, diagnose Oliabo scrapers, check revenue pipeline
- **DB:** `ecosystem_central.public.production_*`

---

## Current State (Aug 31 2026)

| System | Hourly Tracker | Daily Rollup | Reactions |
|--------|----------------|--------------|-----------|
| **SBOS Autonomous Monitor** | ✅ (every 5 min) | N/A | ✅ (every 15 min) |
| **Production Tracking** | ❌ (never run) | ❌ (never run) | ✅ (running) |

**Production Tracking has 8 active alerts (7 CRITICAL) but its collection cron jobs are NOT RUNNING.**

---

## Production Tracking Alerts (8 active)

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

---

## n8n Integration Opportunity

The Production Tracking System is fully built and schema-ready. It just needs **real data**. The email outreach fix is the highest-leverage intervention because it directly addresses 2 alerts (`leads_with_email_hour`, `emails_sent_hour`) and enables engagement metrics.

See `n8n-workflow-management` skill → `references/production-tracking-integration-aug31-2026.md` for the full integration plan.

---

## Why This Matters for SBOS Autonomous Monitor

The SBOS Autonomous Monitor's `msv_production` check was **originally querying the dead `gamma_fleet.msv_queue` table** (no updates since Jun 22). It was fixed to monitor `people.people.msv_date` instead.

The Production Tracking System's `msv_pipeline.msv_lookup_throughput` metric (target 2708/hr, currently 316) uses `pipeline_metrics` table which is also a dead gamma_fleet source. This needs the same fix.

**Cross-system lesson:** Both monitors were checking the wrong MSV source. The active MSV enrichment flows through `people_enricher` writing to `people.people.msv_date` and `pipeline_throughput` table.

---

## Reaction Engine Run — Aug 31 2026 (This Session)

Ran `production_reactions.py` against 7 active alerts:

| Alert | Severity | Reaction | Result |
|-------|----------|----------|--------|
| revenue.revenue_hour | CRITICAL | check_revenue_pipeline | **0 sold deals, 0 velocity events (7 days)** → **Escalated to Brian immediately** |
| oliabo_leads.leads_produced_hour | CRITICAL | check_oliabo_scrapers | **314 leads created in last hour** — scrapers ARE working (alert window/stale) |
| oliabo_leads.leads_with_email_hour | CRITICAL | check_email_pipeline | **0 enriched pipeline records** → Will escalate after 60 min |
| oliabo_signups.personal_signups_hourly | CRITICAL | check_oliabo_pipeline | **634,443 leads with email in lead_scraper, but 0 in oliabo_pipelines for Brian** → Will escalate after 30 min |
| msv_pipeline.msv_lookup_throughput | CRITICAL | restart_msv_lookup | ✅ **Sent HUP to 30 MSV worker PIDs** |
| vera_enricher.vera_throughput | CRITICAL | restart_vera_worker | ✅ **Sent HUP to PID 36262** |
| oliabo_leads.leads_total | WARNING | (no auto-reaction) | Tracking at 17,755/50,000 (35%) |

### Key Findings Requiring Attention

1. **Revenue Pipeline Dead** — 2,502 graded deals, 5,042 scrapped, **0 sold**, **0 velocity events in 7 days**. Immediate Brian escalation triggered.

2. **Oliabo Acquisition → Enrollment Gap** — 634K+ leads with emails in `lead_scraper.oliabo_leads`, but **zero** in `oliabo_pipelines` where `enrolled_by_user_id = 2` (Brian). No enrollments in 7 days. The outreach gate never opened.

3. **Email Enrichment Broken** — 0 enriched pipeline records for oliabo cities despite massive lead pool.

4. **MSV & Vera Workers Restarted** — Both received HUP signals; should recover throughput on next cycle.

The engine marked all alerts as acknowledged. The oliabo_signups and email_pipeline alerts will auto-escalate to Brian if not resolved within their escalation windows (30/60 min).

---

## Diagnostic Rule

When investigating "production is zero" alerts:
1. Check WHICH monitoring system is firing (SBOS vs Production Tracking)
2. Verify the metric's SOURCE TABLE is the current active pipeline
3. The Production Tracking System is the one that should receive n8n-feeded data