---
name: velocity-instrumentation
version: 1.1.0
description: "Unified revenue velocity instrumentation system — event emitters for all 5 streams, weekly/daily aggregation, alerting, dashboard, and Telegram delivery. Built as Saturday Deliberation Tasks 8/9 output."
author: Altair
tags: [velocity, instrumentation, revenue-ops, postgres, telegram, cron, multi-stream]
requires:
  - python3
  - psycopg2
  - tabulate
  - aiohttp (for Telegram)
provides:
  - velocity_schema.sql (188 lines) — unified event stream + weekly aggregates + alert functions
  - velocity_emitter.py (366+ lines) — single library, 5 stream emitters, batch emission, PG pooling
  - velocity_aggregator.py — weekly (Sun 23:30 CT) + daily (6:00 CT) cron modes
  - velocity_dashboard.py — CLI: --weekly, --daily, --stream, --alerts
  - velocity_telegram.py — async alerts, weekly summary, severity routing
  - velocity_integration_test.py — end-to-end test with sample data
  - Cron jobs: velocity-weekly-aggregation, velocity-daily-update, velocity-weekly-alerts, velocity-daily-alerts
  - references/emitter-signatures.md — quick reference for agent integration
  - references/alert-thresholds.md — configured thresholds per stream
  - references/integration-test-results.md — Jul 6-12 sample week results
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Velocity Instrumentation System

## Overview

The **Velocity Instrumentation System** is a unified revenue operations layer that tracks deal flow velocity across all 5 revenue streams in the SuccessBrianOS ecosystem. It was built as the output of **Saturday Deliberation Tasks 8 & 9** (July 18, 2026) where multi-agent consensus (95%) identified velocity instrumentation as the **#1 blocker across all revenue streams**.

**Core Principle**: One event stream, one aggregator, one dashboard, one alert system — for all revenue. No per-stream silos.

## Five Revenue Streams

| Stream | Agent Owner | Primary Metrics |
|--------|-------------|-----------------|
| **marketplace** | DealsDesk | deals/week, buy_score_pass_rate, avg_days_to_flip, avg_profit_per_deal |
| **real_estate** | Oliabo-lead / Real-estate-lead | leads/week, qualified_buyers, acquired, closed, commission_revenue |
| **affiliate** | Meghan-assist-1 | campaigns, clicks, conversions, revenue_per_post |
| **content** | Blog Specialist / Meghan-assist-2 | posts/week, traffic_per_post, affiliate_revenue_per_post |
| **training** | Lyra | inference_requests/week, tokens_per_inference, revenue_per_inference |

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AGENTS (5 streams)                           │
│  DealsDesk  │  Oliabo-lead  │  Meghan-A1  │  Blog/A2  │  Lyra  │
└──────────────┴────────────────┴─────────────┴───────────┴───────┘
       │            │              │             │           │
       ▼            ▼              ▼             ▼           ▼
┌─────────────────────────────────────────────────────────────────┐
│              velocity_emitter.py (Unified Library)              │
│  emit_marketplace_*  │  emit_real_estate_*  │  emit_affiliate_* │
│  emit_content_*      │  emit_training_*      │  batch_emit()    │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│              PostgreSQL: ecosystem_central                      │
│  ┌─────────────────┐  ┌──────────────────────┐  ┌────────────┐  │
│  │ velocity_events │  │ velocity_weekly_agg  │  │velocity_al │  │
│  │  (event stream) │  │ (12 metrics/stream)  │  │ (thresholds)│  │
│  └─────────────────┘  └──────────────────────┘  └────────────┘  │
│       ▲                    ▲                     ▲               │
│       │                    │                     │               │
│       ▼                    ▼                     ▼               │
│  velocity_aggregator.py (weekly/daily cron)                    │
└─────────────────────────────────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
       velocity_dashboard.py        velocity_telegram.py
       (--weekly/--daily/           (async send, weekly
        --alerts CLI)               summary + daily alerts)
```

## Core Components

### 1. Database Schema (`velocity_schema.sql`)

**Tables:**
- `velocity_events` — unified event stream (stream, event_type, entity_id, entity_type, agent_source, metadata JSONB, revenue_usd, cost_usd, timestamp)
- `velocity_weekly_aggregates` — 12 precomputed metrics per stream per week
- `velocity_alerts` — threshold violations with severity (warning/critical), acknowledgment tracking

**Functions:**
- `compute_velocity_aggregates(p_week_start)` — computes all metrics for a week
- `check_velocity_alerts(p_week_start)` — evaluates thresholds, inserts alerts

**Indexes:** 6 indexes on `velocity_events` for stream/time/entity lookups.

### 2. Event Emitter Library (`velocity_emitter.py`)

**Single import for all agents:**
```python
from velocity_emitter import (
    emit_marketplace_listing, emit_marketplace_qualified, emit_marketplace_acquired, emit_marketplace_flipped,
    emit_real_estate_lead, emit_real_estate_buyer, emit_real_estate_closing,
    emit_affiliate_campaign, emit_affiliate_click, emit_affiliate_conversion,
    emit_content_post, emit_content_traffic, emit_content_affiliate_revenue,
    emit_training_inference_request, emit_training_revenue,
    VelocityEmitter, batch_emit,
    get_weekly_metrics, get_unacknowledged_alerts, velocity_cursor
)
```

**Key Features:**
- PostgreSQL connection pooling (ThreadedConnectionPool)
- Context manager (`VelocityEmitter`) for batch emission with single commit
- Optional `timestamp` parameter on **ALL** emitters for historical backfill
- `batch_emit(events_list)` for high-throughput scenarios
- Query helpers: `get_weekly_metrics(stream)`, `get_unacknowledged_alerts()`

**Training Emitter Signature (IMPORTANT - positional):**
```python
emit_training_revenue(job_id, revenue: float, cost: float, metadata, timestamp)
# NOT: emit_training_revenue(job_id, revenue_usd=..., cost_usd=...)
```

### 3. Aggregator (`velocity_aggregator.py`)

**Two Modes:**
- `run_weekly_aggregation()` — Full week metrics + alert check (Sun 23:30 CT cron)
- `run_daily_update()` — Rolling 7-day metrics for intra-week visibility (Daily 6:00 CT cron)

**Metrics Computed Per Stream:**
| Marketplace | Real Estate | Affiliate | Content | Training |
|-------------|-------------|-----------|---------|----------|
| deals_entered | leads_entered | campaigns | posts | inference_requests |
| deals_qualified | buyers_qualified | — | — | — |
| deals_acquired | — | — | — | — |
| deals_flipped | closings | conversions | revenue_posts | revenue_events |
| buy_score_pass_rate | qualified_buyer_rate | conversion_rate | traffic_per_post | tokens_per_inference |
| avg_days_to_flip | avg_days_to_close | — | affiliate_rev_per_post | revenue_per_inference |
| avg_profit_per_deal | commission_per_deal | revenue_per_post | — | — |

### 4. Dashboard (`velocity_dashboard.py`)

**CLI Interface:**
```bash
python3 velocity_dashboard.py --weekly        # Full week metrics table
python3 velocity_dashboard.py --daily         # Rolling 7-day metrics
python3 velocity_dashboard.py --stream marketplace  # Single stream
python3 velocity_dashboard.py --alerts        # Active alerts
```

**Output:** Formatted tables via `tabulate` library.

### 5. Telegram Alerts (`velocity_telegram.py`)

**Commands:**
```bash
python3 velocity_telegram.py --both    # Weekly summary + unacknowledged alerts
python3 velocity_telegram.py --summary # Weekly summary only
python3 velocity_telegram.py --alerts  # Alerts only
```

**Features:**
- Async send via aiohttp
- Severity routing (🔴 critical, 🟡 warning)
- Weekly summary with per-stream metrics table
- Alert formatting with stream, metric, current value, threshold, severity

### 6. Integration Test (`velocity_integration_test.py`)

End-to-end test with realistic sample data (Jul 6–12 week):
- Emits events across all 5 streams
- Runs weekly aggregation
- Verifies dashboard output
- Checks alert triggering
- **Exit code 0 = system operational**

## Cron Jobs (Registered)

| Job | Schedule | Purpose |
|-----|----------|---------|
| `velocity-weekly-aggregation` | `30 23 * * 0` (Sun 23:30 CT) | Compute weekly metrics, check alerts |
| `velocity-daily-update` | `0 6 * * *` (Daily 6:00 CT) | Rolling 7-day metrics |
| `velocity-weekly-alerts` | `0 9 * * 1` (Mon 9:00 CT) | Weekly summary + alerts → Telegram |
| `velocity-daily-alerts` | `0 9 * * 2,3,4,5,6` (Tue-Sat 9:00 CT) | Intra-week alerts → Telegram |

## Alert Thresholds

Configured in `velocity_schema.sql` via `INSERT INTO velocity_alerts` seed data.

**Key Thresholds:**
| Stream | Metric | Warning | Critical |
|--------|--------|---------|----------|
| marketplace | deals_entered_week | < 5 | < 2 |
| marketplace | buy_score_pass_rate | < 20% | < 10% |
| marketplace | avg_days_to_flip | > 21 | > 30 |
| marketplace | avg_profit_per_deal | < $50 | < $0 |
| real_estate | leads_per_week | < 3 | < 1 |
| real_estate | qualified_buyer_rate | < 30% | < 15% |
| affiliate | campaigns_per_week | < 2 | < 1 |
| affiliate | conversion_rate | < 5% | < 2% |
| content | posts_per_week | < 3 | < 1 |
| content | traffic_per_post | < 100 | < 50 |
| training | inference_requests_week | < 10 | < 3 |
| training | revenue_per_inference | < $0.0001 | < $0.00005 |

## Agent Integration Guide

Each agent should import `velocity_emitter` and call the appropriate emitters at key pipeline milestones:

**DealsDesk** (in grading engine + flip logic):
```python
emit_marketplace_listing(listing_id, title, 'eBay', asking_price, metadata)
# ... after Buy Score computed ...
if buy_score >= 1.2:
    emit_marketplace_qualified(listing_id, buy_score, metadata)
# ... after purchase ...
emit_marketplace_acquired(listing_id, purchase_price, metadata)
# ... after flip ...
emit_marketplace_flipped(listing_id, sale_price, days_held, metadata)
# ... after settlement ...
# settle_deal_sale() records actual_resale, calculates net_profit, triggers reinvest_profit()
# See dealsdesk-ecosystem skill for the full financial feedback loop pattern
```

**Oliabo-lead / Real-estate-lead** (in lead pipeline):
```python
emit_real_estate_lead(lead_id, 'tax_lien', asking_price, metadata)
emit_real_estate_buyer(lead_id, buyer_id, budget, criteria, metadata)
emit_real_estate_closing(lead_id, buyer_id, sale_price, commission, metadata)
```

**Meghan-assist-1** (affiliate campaigns):
```python
emit_affiliate_campaign(campaign_id, 'MunchEye', offer_name, metadata)
emit_affiliate_click(campaign_id, click_id, metadata)
emit_affiliate_conversion(campaign_id, conversion_id, revenue_usd, metadata)
```

**Blog Specialist / Meghan-assist-2** (content pipeline):
```python
emit_content_post(post_id, 'Medium', title, metadata)
emit_content_traffic(post_id, views, clicks, metadata)
emit_content_affiliate_revenue(post_id, revenue_usd, metadata)
```

**Lyra** (training inference API):
```python
emit_training_inference_request(job_id, 'gemma-4-12b-altair', tokens_in, tokens_out, metadata)
emit_training_revenue(job_id, revenue_usd, cost_usd, metadata)  # POSITIONAL!
```

## Pitfalls

- **⚠️ TEST DATA CONTAMINATION (Aug 8, 2026):** Entity IDs like `TEST-MKT-*`, `MKT-*`, or `LOW-*` indicate synthetic/test data, not real transactions. The Jul 6 week had 47 test events across all 5 streams — these rolled up into `velocity_metrics` showing fake profits/losses (e.g., marketplace -$125 that appeared to be a real loss but was test data). **Always verify entity IDs against known test patterns before reporting revenue.** Query: `SELECT entity_id, COUNT(*) FROM velocity_events WHERE entity_id LIKE 'TEST-%' OR entity_id LIKE 'MKT-%' GROUP BY entity_id;` — purge any matches before aggregating.
- **Aggregated metrics can hide test data.** `velocity_metrics` computes totals from `velocity_events`. If test events exist in the raw stream, the aggregated metrics are contaminated. Always audit the raw events before trusting aggregated numbers.
- **Zero events since Jul 19 across all streams** — not a system failure but an adoption gap. No agent imports `velocity_emitter`. The infrastructure works; agents aren't using it. See `references/adoption-gap-aug2026.md`.
- **⚠️ VELOCITY_EVENTS STALENESS DETECTION (Sep 2026):** The `velocity_events` table may appear healthy in monitoring checks but have stale data indicating emission pipeline failure. Always verify both:
  - Layer 1 (Process): Are emitter processes running and sending heartbeats?
  - Layer 2 (Data Flow): Is the `velocity_events` table actually receiving new events?

  **Detection Query:**
  ```sql
  SELECT 
    stream,
    MAX(timestamp) as last_event,
    NOW() - MAX(timestamp) as staleness
  FROM velocity_events
  GROUP BY stream
  ORDER BY staleness DESC;
  ```

  **Response to Staleness:**
  1. Verify agent emitter imports: Check if agents have `from velocity_emitter import ...` statements
  2. Check emitter library health: Is `velocity_emitter.py` present and importable?
  3. Check database connectivity: Can emitters connect to `ecosystem_central`?
  4. Check for errors in agent logs related to emission
  5. If emitters are running but no events, investigate:
     - Silent exceptions in emitter calls
     - Transaction commit failures
     - Connection pool exhaustion
     - Timestamp generation issues

- **⚠️ CROSS-SYSTEM STALENESS CORRELATION (Sep 16, 2026):** When velocity_events is stale, ALWAYS cross-check `monitoring_system_health`, `pipeline_throughput`, and `pipeline_health` tables in the same pass. Sep 16 confirmed: velocity_events 67-70d stale + monitoring_system_health 1,538 entries >30min old + pipeline_health cron stalled 5+ days = **systemic infrastructure failure**, not just an adoption gap. Three-table staleness check:
  ```sql
  SELECT stream, MAX(timestamp) FROM velocity_events GROUP BY stream;
  SELECT COUNT(*) FROM monitoring_system_health WHERE checked_at < NOW() - INTERVAL '30min';
  SELECT MAX(check_time) FROM pipeline_health;
  ```
  **If ALL three are stale/stalling, escalate via A2A immediately — this is a systemic crisis requiring Brian's decision.**

- **⚠️ PROCESS SUPERVISION GAP (Sep 16, 2026):** vera_enricher and thatsthem scrapers may run as raw `ps` processes but NOT be systemd-supervised (service INACTIVE). On Sep 16, vera-enricher.service was INACTIVE while PID 16986 ran unattended; 3 thatsthem PIDs (40001/40112/15862) were zombie/zombie-adjacent for 5-8 days with `thatsthem-scraper@1/@2` services INACTIVE. **Always verify:** `systemctl is-active vera-enricher thatsthem-scraper thatsthem-slow`. If INACTIVE but PIDs exist, they're orphaned/self-restarted and will die on reboot. Report as critical finding.

| File | Location | Purpose |
|------|----------|---------|
| `velocity_schema.sql` | `/home/successbrian/` | DDL + functions |
| `velocity_emitter.py` | `/home/successbrian/` | Unified emitter library |
| `velocity_aggregator.py` | `/home/successbrian/` | Weekly/daily aggregator |
| `velocity_dashboard.py` | `/home/successbrian/` | CLI dashboard |
| `velocity_telegram.py` | `/home/successbrian/` | Telegram alerts |
| `velocity_integration_test.py` | `/home/successbrian/` | End-to-end test |

## References

- `references/emitter-signatures.md` — Quick reference for agent integration
- `references/alert-thresholds.md` — Full threshold table with rationale
- `references/integration-test-results.md` — Jul 6-12 sample week detailed results
- `references/cross-system-health-check.sql` — 5-query set for correlated staleness detection across velocity_events, monitoring_system_health, pipeline_throughput, pipeline_health

## Related Skills

- `saturday-deliberation` — Source deliberation (Tasks 8/9), see `references/velocity-instrumentation-deliberation-output.md`
- `dealsdesk-ecosystem` — Marketplace stream owner, integrates marketplace emitters
- `ecosystem-orchestration` — Daily rhythm, agent check-in, velocity metrics part of ecosystem health
- `ecosystem-orchestration` `references/ecosystem-financial-aggregation.md` — Unified financial dashboard: 3-layer aggregation (DealsDesk + Oliabo), tracking (monthly_cashflow actuals), delivery (Telegram + A2A outbox). The PM agent's daily report includes financial metrics from this layer.