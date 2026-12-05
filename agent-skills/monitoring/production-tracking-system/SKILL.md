---
name: production-tracking-system
description: Track hourly/daily metrics, alert on misses, auto-react.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Production Tracking System — Agent Operational Reference

## What it does
Tracks real production metrics hourly/daily, fires alerts when goals are missed, and triggers auto-reactions.

## Tables (ecosystem_central)
- `production_targets` — metric definitions, hourly/daily targets, goal wiring
- `production_hourly` — per-hour snapshots (bucket, value, attainment, alert status)
- `production_daily` — daily rollups with trend vs 3d/7d averages
- `production_alerts` — active alerts with severity, suggested_action, escalation state

## Scripts (at ~/.hermes/scripts/)
- `production_tracker.py` — hourly collection + daily rollup
  - `python3 production_tracker.py` — collect hourly
  - `python3 production_tracker.py --daily --date today` — daily rollup
- `production_status.py` — agent query tool
  - `production_status.py` — all active goals summary
  - `production_status.py --goal 4` — specific goal with metrics + alerts
  - `production_status.py --alerts` — just active alerts
  - `production_status.py --json` — JSON output
  - `production_status.py --window 24` — last N hours aggregate
- `production_reactions.py` — auto-fix engine
  - `production_reactions.py --dry-run` — what would fire
  - `production_reactions.py --fix-msv` — restart MSV workers
  - `production_reactions.py --fix-oliabo` — diagnose Oliabo scrapers
  - `production_reactions.py --fix-revenue` — diagnose revenue pipeline

## Pipelines tracked
- **oliabo_leads** — leads/hr (target 45), emails/hr (target 40), total vs 50K
  - Active feed: `ecosystem_central.lead_scraper.oliabo_leads` (created_at)
  - Secondary feed: `people_unified.people.people` with `source LIKE '%search%'` (created_date)
  - Do NOT query the legacy `lead_scraper` database — it is stale and causes false-zero alerts.
- **msv_pipeline** — lookup throughput (target 2708/hr), enrich backlog
- **revenue** — $/hr (target $6.85), daily (target $164), flips (target 5), deals sold (target 1)
- **people_enriched** — enrichment rate, emails added/sent
- **vera_enricher** — backlog, throughput

## Alert thresholds
- `warning` — < 70% of hourly target
- `critical` — < 40% of hourly target, or any revenue gap
- Escalation to Brian: 30-60 min depending on metric

## Auto-reactions
| Metric | Action | Escalate after |
|--------|--------|---------------|
| msv_lookup_throughput | restart_msv_lookup | 60 min |
| msv_enrich_pending | restart_msv_enrich | 120 min |
| leads_produced_hour | check_oliabo_scrapers | 30 min |
| leads_with_email_hour | check_email_pipeline | 60 min |
| revenue_* | check_revenue_pipeline | immediate |
| vera.backlog | restart_vera_worker | 60 min |
| emails_sent_hour | check_email_pipeline | 30 min |

## DB creds
Host: 127.0.0.1:5432, DB: ecosystem_central, user: postgres, pass: sombalance
