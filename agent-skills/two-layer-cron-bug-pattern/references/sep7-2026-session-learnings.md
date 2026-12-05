## Sep 7 2026 Altair Pipeline Health Check Session Learnings

### Root Cause Confirmed: DeepSeek −$0.35 Hard Stop
- `is_available=false` is now a confirmed hard stop for ALL enrichment, not a forecast
- Balance-check fix deployed: `scripts/check-deepseek-balance.sh` was reading from wrong config
- Manual top-up required at platform.deepseek.com/account (CloudFront blocks automated checks)
- Balance trend: 100.05 → 73.71 → 29.08 → 8.89 → 1.39 → $-0.35; background drain ~$7.5/hr even in quiet windows
- Fallback chain degrading: KiloCode free models returning 404/429

### Two-Layer Cron Bug CONFIRMED Fleet-Wide
**Layer 1**: Scheduler dead despite healthy gateway + valid keys
- `last_run_at` stale since Jun 15 in dead-mlm
- 11 cron jobs in ERROR_STATUS: scout-health-check, intel-scraper-hourly, intel-daily-eval, altair-question-loop, altair-intel-scraper, altair-research-broadcaster, dealsdesk-bus-report, dealsdesk-continuous-grader, craigslist-body-fetcher, production-tracker-daily, telemetry-daily-summary

**Layer 2**: Followup job queries wrong table
- `lead_scraper.email_events` instead of `people.email_tracking`
- Any agent with "healthy but silent" cron must check BOTH layers

### Data Quality Issues
- **115 people records** from scout sources have NULL occupation — prevents targeted enrichment routing
- **10 stale leads** (>3d in new/empty status) need triage: bump/reassign/mark-cold
- **1,155 Oliabo leads** missing emails — Vera enrichment backlog is single biggest revenue unblock
- **velocity_events**: 49-60 days stale (last event 2026-07-11), only 25 total events across 4 streams

### Mastodon Prospecting Validated
- Confirmed 10 real EVOO prospects via federated search
- Only working B2B channel out of multiple tested — replicate across professional verticals

### Infrastructure Improvements
- **Disk pressure relieved**: 73% free (484G, improved from 89% AM)
- **Load reduced**: 19.63 (down from 54.84) by terminating stuck processes
- /tmp ~129G unaccounted — investigate cleanup

### Service Health vs Dependency Health
- Enrichment service monitor reports services as healthy/running while enrichment throughput remains zero due to upstream dependencies (DeepSeek API key hard stop)
- This demonstrates a third layer: dependency health must be monitored alongside service health and cron job health

### ERROR_STATUS Jobs (This Session)
scout-health-check, intel-scraper-hourly, intel-daily-eval, altair-question-loop, altair-intel-scraper, altair-research-broadcaster, dealsdesk-bus-report, dealsdesk-continuous-grader, craigslist-body-fetcher, production-tracker-daily, telemetry-daily-summary, coin-promoter-scout

### Action Items
- DeepSeek key rotation
- Email contactability gap fix
- Warm lead authorization
- SBOS Harness: 3/15 gates passed, 34 planning projects, 0 stalled
- 17 critical unanswered refs requiring Brian/DD/Oliabo/Meghan/Vera attention