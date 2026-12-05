# Sep 8 2026 — Current Hour Ecosystem Analysis

## Session Summary

This session ran the :30 past the hour ecosystem analysis check, verifying system state, applying fixes, and pushing questions to Brian's Telegram queue.

## Key Findings

### Data Quality Issues

- **115 people records from scout sources have NULL occupation** - prevents targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.

- **10 stale leads (>3d in new/empty status) need triage**: bump/reassign/mark-cold. These are leads that have been in "new" or empty status for over 3 days without proper follow-up.

### Enrichment Pipeline Status

- **1,155 Oliabo leads missing emails** — Vera enrichment backlog is the single biggest revenue unblock. Priority for enrichment pipeline health check.

- **Mastodon prospecting WORKS for niche verticals**: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.

- **DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC)** — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).

- **Balance-check fix DEPLOYED**: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs.

### Infrastructure Status

- **Disk pressure relieved**: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.

- **retired `train_altair_brain` (Jul)** — freed ~80 CPU load + ~17GB RAM, biggest resource release this year.

- **SearXNG HN Algolia deployed** — build_pricer match rate 6.4%→29.0%.

- **idx_people_created_date verified Index Only Scan** — query acceleration on people_unified.people.

### Production Tracker Alerts

- **Production tracker alert firing**: 3 new critical alerts fired when metrics fell below threshold (oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour); deduplication prevents alert flooding by checking existing unacknowledged unresolved alerts before creating new rows.

- **DeepSeek hard stop interaction**: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 (dependency health) alongside Layers 1 & 2.

### Session-Specific Additions

- **DealsDesk DL360 snipe**: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit).

- **Vera enrichment**: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop).

- **Both examples demonstrate that 'service healthy' ≠ 'data produced'; always verify dependency health alongside cron/scheduler health.

## Questions to Brian (priority=3, one per message)

1. **DealsDesk outbox sparsity**: 1 message in 24h vs 131 listings. Outbox for alerts/notifications vs per-listing? Expected cadence?

2. **MSV zero-write metrics**: new_people: 0/hr/0/day and relatives: 0/hr/0/day despite 8/8 active scrapers. Investigate enrichment pipeline, or expected?

3. **Two-layer cron bug audit**: Fleet-wide pattern — Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events vs people.email_tracking). Which campaign cron jobs need auditing before next huddle?

## Fixes Applied

- **DeepSeek balance-check fix**: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs. Confirmed −$0.35 at 22:40 UTC, automated checks blocked, manual top-up at platform.deepseek.com/account required.

- **Two-layer cron bug pattern**: Confirmed fleet-wide across multiple profiles (vera, oliabo-edina, lyra, dealsdesk, real-estate-lead, oliabo-lead, oliabo-followup). Any agent with "healthy but silent" cron must check BOTH layers: scheduler health AND correct table queries in followup jobs.

## Pitfalls (Updated)

- **Assuming scheduler health = data output**: Even when gateway is healthy and keys are valid, cron can silently produce zero output. Must verify both Layer 1 (scheduler/health) and Layer 2 (correct table queries, dependency health).

- **DeepSeek negative balance hard stop**: Balance going negative (−$0.35) is a hard stop for ALL DeepSeek-funded enrichment, not just a warning or forecast. Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).

- **Layer 3 (dependency health)**: Service can be healthy/running while enrichment throughput remains zero due to upstream dependencies (DeepSeek API key hard stop, external API rate limits like eBay 429). Always monitor dependency health alongside cron/scheduler health.

- **Script field mismatch**: AI-agent cron jobs with wrong or missing `script` field in jobs.json can report `last_status: ok` while the agent doesn't know what to execute. Always verify script existence for every job reporting `last_status: ok`.

- **MSV zero-write metrics (new_people/relatives at 0)**: Despite 8/8 active scrapers, these metrics are not being written. Indicates enrichment pipeline gap — not all active scrapers guarantee metric output.

- **115 people records NULL occupation**: Prevents targeted enrichment routing at ingestion. Must add NOT NULL + default 'unknown' constraint.

- **10 stale leads (>3d in new/empty status)**: Require triage — bump, reassign, or mark-cold. Do not let leads stagnate in new/empty status.

*Session date: 2026-09-08*