# Sep 1 2026 Production Reaction Run — 20:38 UTC-5

## Context
Cron-triggered production reaction engine run. Pre-run script reported 8 alerts with current values at zero. Live metric state at 20:00 hourly bucket showed most metrics had already recovered.

## Alerts processed
33 unresolved alerts spanning oliabo_leads, oliabo_signups, msv_pipeline, revenue, vera_enricher, email_engagement.

## Actions executed
- MSV systemd restart × 3
- Vera TERM + fresh spawn × 3
- Brian escalation for revenue/signups (deduped)

## Key finding: stale alert data drives false reactions
Engine acted on historical alert values while production_hourly 20:00 bucket showed recovery:
- leads_produced_hour = 281.0 (target 45) — EXCEEDING
- leads_with_email_hour = 263.0 (target 40) — EXCEEDING
- emails_sent_hour = 11.0 (target 100) — low but not dead
- msv_lookup_throughput = 500.0 (target 2708) — below target but actively producing
- vera_throughput = 0.0 — queue empty, worker healthy idle

## Damage from unnecessary restarts
- MSV: 3 systemd restarts killed in-flight Firefox scraping cycles and did not fix transient psycopg2 SSL errors.
- Vera: 3 kill/respawn cycles on a correctly idle worker. Accumulated duplicate PIDs across cycles.

## Root cause
production_reactions.py treats production_alerts WHERE resolved=false as ground truth without re-verifying production_hourly.

## Vera-specific finding
vera_throughput = 0 + running process = healthy idle, NOT a failure. Check people_unified.people.tasks for pending vera_enrich rows before restarting.

## MSV-specific finding
msv_lookup_throughput below target + active scraper logs = external throttling, not dead workers. Check pgrep -af msv_scraper | wc -l (should be >=20) before restarting.
