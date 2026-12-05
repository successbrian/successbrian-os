# Quick Check: Two-Layer Cron Bug Pattern (Sep 2026)

**Purpose**: Rapid verification that a "healthy but silent" cron job is actually producing data. Run these checks before escalating.

## Layer 1: Scheduler Health
- [ ] `last_run_at` is recent (not stale since Jun 15)
- [ ] Job dispatch status: `ok` with recent timestamp
- [ ] Scheduler process running (check `ps aux | grep cron`)
- [ ] No missing cron entries (`crontab -l | grep <job_name>` returns the entry)

## Layer 2: Script/Table Verification
- [ ] Followup job queries correct table (NOT `lead_scraper.email_events`, should be `people.email_tracking`)
- [ ] Script field in `jobs.json` matches actual filename at resolved path
- [ ] `workdir` set correctly for AI-agent jobs
- [ ] Script exists at `os.path.join(workdir, script)` path

## Layer 3: Dependency Health (NEW Sep 2026)
- [ ] **DeepSeek balance**: Run `/home/successbrian/.hermes/profiles/altair/scripts/check-deepseek-balance.sh`
  - Negative balance = HARD STOP for ALL DeepSeek-funded enrichment (`is_available=false`)
  - Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks)
- [ ] eBay API rate limit: 429 responses despite cron running indicate Layer 2 external API limit
- [ ] Playwright/Scraper dependencies: service running but 0 output despite playwright running (DeepSeek hard stop)

## Key Learning (Sep 8 2026)
- `'service healthy' ≠ 'data produced'` — always verify all three layers
- DealsDesk DL360 snipe: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h
- Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop)
- 115 people records from scout sources have NULL occupation blocking targeted enrichment routing
- 1,155 Oliabo leads missing emails — Vera enrichment backlog is biggest revenue unblock
- Mastodon prospecting WORKS for niche verticals: 10 real EVOO prospects via federated search

## Detection Procedure (from skill)
1. System Health Check: `df -h /`, `uptime`, `ps aux | grep -E "(hermes|gateway|cron|enrich)" | grep -v grep | wc -l`
2. A2A Hub: `curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'`
3. Layer 2 Table Verification: Check cron jobs for correct table usage