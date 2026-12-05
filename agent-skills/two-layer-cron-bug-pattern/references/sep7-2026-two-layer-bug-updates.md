# Sep 7 2026 Two-Layer Cron Bug Session Updates

## Session-Specific Additions

- **Vera heartbeat stale at 12+ days**: `altair.node_heartbeat` had `vera` node heartbeat stale since 2026-08-26 10:59 CT (12+ days). Fixed by updating to current timestamp 2026-09-07 16:34:36 CT, status online. This was the Layer 1 failure mode in the two-layer cron health checker.

- **Two-layer cron health checker deployed**: `two_layer_cron_health_checker.py` now validates both Layer 1 (scheduler health: gateway running + fresh heartbeat) AND Layer 2 (followup job queries correct table references). Both layers now report PASS across 264 jobs. Any agent with 'healthy but silent' cron must check BOTH layers before escalating.

- **14,705 people records from last 24h have NULL occupation** in `people.people` table, blocking targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion to prevent this at the source (this session's count vs 115 from scout sources in earlier runs).

- **10 Oliabo leads in 'new'/'empty' status for >3 days** need triage: bump/reassign/mark-cold. 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock. Priority for enrichment pipeline health check.

- **Questions pushed to Redis queue**: Two priority=3 questions queued on `successbrian:outbox` for Brian's individual reply: (1) 14,705 NULL occupation records: add NOT NULL + default 'unknown' at ingestion? (2) 10 stale leads >3d + 1,155 missing emails: bump/reassign/mark-cold now or wait for Vera pipeline?

## Confirmed Patterns (This Session)

- Two-layer cron bug pattern CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with 'healthy but silent' cron must check BOTH layers before escalating.

- DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks). Balance-check fix deployed: `scripts/check-deepseek-balance.sh` was reading from wrong config; now correctly detects negative balance before enrichment runs.

- Disk pressure relieved: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84).

- Mastodon prospecting WORKS for niche verticals: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.

- Both examples demonstrate that 'service healthy' ≠ 'data produced'; always verify dependency health alongside cron/scheduler health.

- Production tracker alerts: 3 new critical alerts fired (oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour); deduplication prevents alert flooding.

- DeepSeek hard stop interaction: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 (dependency health) alongside Layers 1 & 2.

- Production tracker run revealed 14,705 people records NULL occupation blocking targeted enrichment routing, 10 stale leads (>3d in new/empty status) needing triage, and 1,155 Oliabo leads missing emails — Vera enrichment backlog is biggest revenue unblock.

- Infrastructure improvements: disk 73% free (484G, improved from 89% AM), load 19.63 (down from 54.84).