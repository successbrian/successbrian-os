# Production Tracking System — Detailed Reference

## Oliabo PremioPay Compensation Plan (Verified Aug 31, 2026)

### Brian's Position
- Free Affiliate, Rank REP (0 PV, 0 GQV, 0 team requirements)
- No purchase required to earn commissions
- 25% of CV on ALL orders from direct retail customers — first order AND every reorder, forever

### Commission Mechanics
| Order Type | Payout Freq | Tree | L1 Retail Customer | L1 Brand Rep |
|------------|-------------|------|--------------------|--------------|
| First order (Sprint) | Weekly | Enroller Tree | 25% of CV | 25% of CV |
| Reorders (Baseline) | Monthly | Placement Tree | 25% of CV | 5% of CV |

- Sprint window: orders with QV within 30 days of enrollment
- Customer stays retail → 25% forever. Upgrades to Brand Rep → drops to 5% on their personal orders
- No tiered rate breaks or decay for direct retail customers

### Unilevel Depth (for reference — not needed for pure retail model)
REP: L1=25% | BRAVA (100PV): L1=25%, L2=2.5% | KAPPA (100PV/1kGQV): L1=25%, L2=2.5%, L3=5% | up to PREMIO 50K: all 8 levels

### Geographic Markets (14 countries)
US, CA, UK, AU, DE, IE, MX, NZ, PH, PT, SG, ZA, SE, BE

### Still Unknown (Back Office Required)
- CV-to-retail ratio per SKU (Zendesk: "Prima - Price, Commissionable and Qualifying Volume")
- Pre-registration cookie duration
- Minimum payout threshold
- Weekly Sprint cutoff day and deposit day
- Back office dashboard UX (real-time vs batch)

## Retail Customer Acquisition Strategy
See `../../oliabo-campaign/references/retail-customer-acquisition-strategy.md` for complete strategy:
- Pain funnel (Flex first-use conversion)
- Practitioner channel (chiros, PTs, FM docs)
- Taste test campaign (vs Gundry)
- Lead reactivation (17,755 existing leads)
- Gift angle + Gundry switcher
- Week 1 execution plan, database schema, success metrics

## Influencer Campaigns (Active)

| Target | Priority | Approach | Status |
|--------|----------|----------|--------|
| Al Bladez (1.38M YT) | #1 | Gut health + cooking, Creator Recovery Kit, relationship-first | Playbook complete, awaiting CV blocker |
| Neil Johnson (Lumberjack Logic, 245K) | #2 | Minnesota entrepreneur, My Pillow parallel, no angle control | Active per Brian override despite brand safety risk |
| Jose Gallegos, Michael Caruso, Ozan Oliver | #3 | Tradesmen, post-shift joint recovery | Targets identified, outreach pending |

See `../../oliabo-campaign/references/influencer-research-log.md` for complete intelligence.

## Model Correction (Aug 31 2026)
The previous model assumed 30 reps on $110/mo autoship with Brian as sponsor. This was incorrect. The actual model:
- Brian is a free Affiliate, not a Rep
- He earns 25% on retail customers, not on rep autoship
- No personal purchase required
- No team building required for the 25% L1 commission
- The 30-signup goal now means 30 retail customers, not 30 reps

## Overview
Built during session 2026-08-31 to move from passive "health OK" monitoring to active "production vs target" management with automatic reactions.

## Tables Created (ecosystem_central.public)

### production_targets
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL | PK |
| pipeline_name | TEXT | e.g., 'oliabo_signups' |
| metric_name | TEXT | e.g., 'personal_signups_hourly' |
| target_hourly | NUMERIC | Target per hour |
| target_daily | NUMERIC | Target per day |
| metric_unit | TEXT | 'signups', 'count', 'revenue_usd' |
| goal_id | INTEGER | FK to goals.id |
| warning_threshold | NUMERIC | % of target for warning (default 0.5) |
| critical_threshold | NUMERIC | % of target for critical (default 0.2) |
| is_active | BOOLEAN | Enable/disable |

### production_hourly
Hourly snapshots with ON CONFLICT upsert on (pipeline_name, hour_bucket, metric_name)

### production_daily
Daily rollups with 3d/7d trends, attainment %, on_track flag

### production_alerts
Active alerts with severity, suggested_action, escalation tracking

## Scripts

### production_tracker.py
Main collection engine. Run hourly at :05, daily at 1am.
- `collect_oliabo_leads()` — leads from lead_scraper.oliabo_leads
- `collect_oliabo_signups()` — personal enrollments from oliabo_pipelines
- `collect_msv_pipeline()` — MSV throughput from pipeline_throughput
- `collect_revenue()` — from velocity_events, deal_pipeline
- `collect_vera_pipeline()` — from vera worker status
- `write_hourly()` — writes to production_hourly, fires alerts
- `write_daily_rollup()` — aggregates to production_daily

### production_status.py
Agent query tool:
- `python3 production_status.py` — all goals summary
- `python3 production_status.py --goal N` — specific goal
- `python3 production_status.py --alerts` — just active alerts
- `python3 production_status.py --json` — machine readable

### production_reactions.py
Auto-fix engine (runs every 15 min):
- Reaction map keyed by "pipeline.metric"
- Each reaction: fix function, escalate_after_minutes, description
- `--dry-run` shows what would fire
- `--fix-msv`, `--fix-oliabo`, `--fix-revenue` manual triggers

## Oliabo Signups Pipeline (added this session)

### Targets (Goal #1601)
| Metric | Hourly Target | Daily Target | Monthly Target |
|--------|--------------|--------------|----------------|
| personal_signups_hourly | 0.041666666666666664 | - | - |
| personal_signups_daily | - | 1.0 | - |
| personal_signups_monthly | - | - | 30 |

### Reaction Functions
- `check_oliabo_pipeline()` — diagnoses pipeline stages, lead availability, recent enrollments
- Escalation: hourly=30min, daily=60min, monthly=120min

### Current State (2026-08-31)
- `oliabo_pipelines` count: 0 (truncated after backfill import)
- Leads with email in lead_scraper: 633,650
- Alerts firing: 3 critical (hourly/daily/monthly = 0)
- Goal #1601: "Oliabo Monthly Signups" — active, priority high

## AnythingLLM Fix (Same Session)
Fixed API key issue blocking workspace 8 (agent-ecosystem) ingestion:
- **Root cause:** Two bugs — wrong DB path (`storage/` vs `server/storage/`), Prisma connection pool caching stale key
- **Fix:** Updated `server/storage/anythingllm.db`, restarted service, regenerated 31-char key
- **Working key:** `ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK` (31 chars)
- **Port:** 3000 (not 3001)
- **Upload endpoint:** `POST /api/v1/document/upload` with `addToWorkspaces` form field