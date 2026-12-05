Sep 5 2026 Session Learnings — Altair Ecosystem Analysis

1. DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC). `is_available=false` is now a confirmed hard stop for enrichment, not a forecast. Automated checks via CloudFront are blocked — manual top-up at platform.deepseek.com/account required. ALL DeepSeek-funded enrichment halts at negative balance.

2. Balance-check fix DEPLOYED: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs.

3. Two-layer cron bug CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers before escalating.

4. 115 people records from scout sources in last 24h have NULL occupation — prevents targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.

5. 10 stale leads (>3d in new/empty status) need triage: bump/reassign/mark-cold. 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock.

6. Mastodon prospecting WORKS for niche verticals: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.

7. Disk pressure relieved: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84).

8. Production tracker DB mapping: production_alerts/production_hourly live in ecosystem_central (not altair). Script connects to 3 DBs: ecosystem_central (production tables + lead_scraper schema), people_unified (people.tasks/emails), and deprecated lead_scraper DB. Schema: pipeline_name, metric_name, threshold_value, triggered_at, acknowledged (bool), resolved (bool). Tracker implements dedup: only inserts new alert when no unack+unresolved row exists for same (pipeline, metric).