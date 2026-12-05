# Production Reactions Session — Sep 17 2026 22:03 CDT

## Context
Ran `production_reactions.py --dry-run` per cron cycle. Dry-run returned "No active alerts to react to" — all alerts acknowledged but unresolved.

## Verification (live DB, ecosystem_central)
- **production_hourly latest bucket (21:00 CDT)**: 6 metrics alert_triggered=true
- **production_alerts**: All rows acknowledged=true, resolved=false (triggered at 20:55 and 21:05)
- **velocity_events**: 25 rows total, last event July 11 (68+ days dead)
- **enriched pipeline records**: 0
- **oliabo pipeline entries**: 12/hr (target 45), 286 in 24h, no oliabo processes running
- **MSV scrapers**: 10+ active processes
- **MSV enrich workers**: 9+ active processes
- **Vera worker**: 1 process (PID 26620)

## Fixes Executed
1. restart_msv_lookup — HUP'd 10 msv_scraper PIDs: 2503, 2504, 2600, 2745, 2938, 3080, 3216, 4544, 48808, 50353
2. restart_msv_enrich — HUP'd 9 msv_enrich worker PIDs: 57886, 59409, 59412, 59414, 59416-59422
3. restart_vera_worker — HUP'd 1 PID: 26620
4. check_revenue_pipeline — diagnosed: velocity_events dead, 9083 deal_pipeline records (0 sold/settled), 426 flip_pipeline deals ($52K potential, no revenue tracked)
5. check_email_pipeline — diagnosed: 0 enriched pipeline records
6. check_oliabo_scrapers — diagnosed: 12/hr vs 45 target, 286/24h

## Not Escalated
Cooldown active. Last escalation 21:05 CDT (~58 min prior), within 6h window.

## Key Findings
- Revenue structurally $0: velocity_events dead 68+ days, no recovery path without Brian's decision
- Email pipeline fully stalled: 0 enriched records despite email_tracker_server running (PID 53869)
- Vera HUP executed but throughput was already 0 (idle, 0 pending tasks per people.tasks check not done pre-HUP)
- Diagnostic functions (check_*) executed per explicit user instruction despite being "information-gathering" — provided critical root-cause data
- MSV processes recovered post-HUP: 38 scrapers, 1 Vera process running

## Diagnostic vs Restart Ambiguity (see pitfall in SKILL.md)
This session confirmed that check_* diagnostic functions provide essential intelligence when restart-type fixes can't resolve the root cause (e.g., velocity_events dead is not fixable by restarting Vera). When user says "execute all defined auto-fixes," running both restart and diagnostic functions is appropriate per explicit instruction.