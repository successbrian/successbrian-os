# Sep 7 2026 — Altair Ecosystem Analysis: Two-Layer Cron Bug Confirmation and System Health

## Session Overview
:this session: Monday, September 07, 2026 — :30 past the hour ecosystem analysis running as a scheduled cron job.

## DeepSeek Balance Hard Stop
- **Balance went NEGATIVE (−$0.35 @ 22:40 UTC)** — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. 
- **Manual top-up required** at platform.deepseek.com/account (CloudFront blocks automated checks).
- **Balance-check fix DEPLOYED**: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs.
- **Background drain pattern**: ~$7.5/hr even during quiet windows, signaling persistent key burn.

## Two-Layer Cron Bug — Fleet-Wide Confirmation
- **Layer 1**: Scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm).
- **Layer 2**: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking).
- **Any agent with "healthy but silent" cron must check BOTH layers before escalating**.
- **Service healthy ≠ data produced**: Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop).
- **DealsDesk DL360 snipe**: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit).

## Data Quality Issues
- **115 people records from scout sources in last 24h have NULL occupation** — prevents targeted enrichment routing. 
- **Recommendation**: Add NOT NULL + default 'unknown' at ingestion to prevent future NULLs.
- **10 stale leads (>3d in new/empty status) need triage**: bump/reassign/mark-cold.
- **1,155 Oliabo leads missing emails** — Vera enrichment backlog is the single biggest revenue unblock. Priority for enrichment pipeline health check.

## Mastodon Prospecting Validation
- **Mastodon prospecting WORKS for niche verticals**: Oliabo-lead confirmed 10 real EVOO prospects via federated search.
- **Only working B2B channel** out of multiple tested — replicate across professional verticals.

## Resource Improvements (Session Delta)
- **Disk pressure relieved**: 73% (484G free, improved from 89% AM start-of-session).
- **Load**: 19.63 (down from 54.84 at session start).
- **/tmp ~129G unaccounted** — investigate cleanup.
- **retired train_altair_brain (Jul)**: freed ~80 CPU load + ~17GB RAM, biggest resource release this year.

## Infrastructure Validations
- **SearXNG HN Algolia deployed**: build_pricer match rate 6.4%→29.0%.
- **idx_people_created_date verified Index Only Scan**: query acceleration on people_unified.people.
- **successbrian-svc daemon**: Active, delivering messages (meghan-alpha: 1352/24h delivered; altair: 67/24h delivered).
- **DealsDesk**: 56 new eBay finds in last 24h; 3596 total in DB.

## Question Loop — Brian Decision Points (Priority=3)
Two questions pushed to successbrian:outbox as individual priority=3 messages for Brian's separate reply:
1. **DeepSeek key restoration**: Top up at platform.deepseek.com/account vs migrate to kilocode/OpenRouter free-tier.
2. **10 stale leads triage**: Bump/reassign/mark-cold? Also: add NOT NULL + default 'unknown' occupation at ingestion?

## Key Pattern Reinforced
`'service healthy' ≠ 'data produced'` — always verify dependency health (API keys, external rate limits, DB constraints) alongside cron/scheduler health.

## Session Reference
:this session — current analysis session. See also references/sep6-2026-session-learnings.md for prior session foundations and references/sep5-2026-session-learnings.md for earlier deepseek/cron bug confirmation.