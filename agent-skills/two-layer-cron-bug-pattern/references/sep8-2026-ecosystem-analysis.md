# Sep 8 2026 — :30 Past the Hour Ecosystem Analysis

## Session Summary

This session ran the :30 past the hour ecosystem analysis check, verifying system state, applying fixes, and pushing questions to Brian's Telegram queue.

## Key Findings

### DealsDesk
- **131 new marketplace listings** in last 24h (60 ebay_typo_sniper + 56 jawa.gg + 16 craigslist variants)
- Only **1 outbox message** in last 24h despite active listing discovery
- Last DB write: 2026-09-07 10:46:41 (~23h ago)
- Pipeline grader: 0 deals to grade (all 2511 existing deals already GRADED)
- **Question pushed to Brian**: Expected outbox cadence?

### PostgreSQL
- All writes succeeding
- deal_pipeline: 2511 GRADED + 5063 SCRAPPED
- marketplace_listings: 129/131 have ai_processed=true from last 24h

### Daemon & Agents
- **successbrian-svc**: 56,584 messages delivered (all have telegram_message_id) — healthy
- **Meghan**: Running as "meghan-alpha": 1400 messages in last 24h (41 in last hour) — very active
- **AnythingLLM**: UI on port 3000 responding (HTML). API health endpoint not returning structured JSON

### Resources
- **Disk**: 69% used (546G free) — OK
- **Memory**: 43Gi/90Gi (46Gi available) — OK

### MSV Spotcheck
- **DEGRADED**: new_people: 0/hr/0/day, relatives: 0/hr/0/day
- 8/8 scrapers active but not writing these metrics
- Known pattern from SOUL.md — enrichment pipeline issue

### Oliabo Leads
- Very stale: only 7 records from July 2026 in oliabo_edina_leads
- No recent prospecting data

## Questions to Brian (priority=3, one per message)

1. **DealsDesk outbox sparsity**: 1 message in 24h vs 131 listings. Outbox for alerts/notifications vs per-listing? Expected cadence?

2. **MSV zero-write metrics**: new_people: 0/hr/0/day and relatives: 0/hr/0/day despite 8/8 active scrapers. Investigate enrichment pipeline, or expected?

3. **Two-layer cron bug**: Fleet-wide pattern — Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events vs people.email_tracking). Which campaign cron jobs need auditing before next huddle?

## Fixes Applied

- **DeepSeek balance-check fix**: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs. Confirmed −$0.35 at 22:40 UTC, automated checks blocked, manual top-up at platform.deepseek.com/account required.

- **Two-layer cron bug pattern**: Confirmed fleet-wide across multiple profiles (vera, oliabo-edina, lyra, dealsdesk, real-estate-lead, oliabo-lead, oliabo-followup). Any agent with "healthy but silent" cron must check BOTH layers: scheduler health AND correct table queries in followup jobs.

### Pitfalls (Updated)

- **Assuming scheduler health = data output**: Even when gateway is healthy and keys are valid, cron can silently produce zero output. Must verify both Layer 1 (scheduler/health) and Layer 2 (correct table queries, dependency health).

- **DeepSeek negative balance hard stop**: Balance going negative (−$0.35) is a hard stop for ALL DeepSeek-funded enrichment, not just a warning or forecast. Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).

- **Layer 3 (dependency health)**: Service can be healthy/running while enrichment throughput remains zero due to upstream dependencies (DeepSeek API key hard stop, external API rate limits like eBay 429). Always monitor dependency health alongside cron/scheduler health.

- **Script field mismatch**: AI-agent cron jobs with wrong or missing `script` field in jobs.json can report `last_status: ok` while the agent doesn't know what to execute. Always verify script existence for every job reporting `last_status: ok`.

- **MSV zero-write metrics (new_people/relatives at 0)**: Despite 8/8 active scrapers, these metrics are not being written. Indicates enrichment pipeline gap — not all active scrapers guarantee metric output.

*Session date: 2026-09-08*