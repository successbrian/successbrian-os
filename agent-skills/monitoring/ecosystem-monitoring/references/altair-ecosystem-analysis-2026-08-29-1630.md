# Altair Ecosystem Analysis — Aug 29, 2026 16:30 (16:32 UTC)

## Systems Checked

### Meghan-alpha
- **Status**: ✅ Strong — 8,639 outbox records in 24h
- **Systemd services**: `meghan-alpha-kilocode.service` + `meghan-alpha.service` — both active
- **Agent name**: `meghan-alpha` (not `meghan`)
- **meghan_intel_bridge**: Cron every 5 min, actively running

### successbrian-svc
- **Status**: ✅ Active (running since Aug 27 21:57, PID 46429)
- **Last delivery**: 11:32:21 (~5h ago) — meghan-alpha messages
- **Redis queue**: 0 pending (consumed all messages)
- **One retry observed**: 11:31:27 "Send failed" → "Re-queued (retry 1/3)" → succeeded 11:31:28

### AnythingLLM
- **Status**: ✅ Online — `curl localhost:3001/api/ping` → `{"online":true}` (HTTP 200)

### PostgreSQL
- **DB writes**: ✅ Succeeding — `marketplace_listings` updated 2026-08-29 09:58
- **Outbox table location**: `ecosystem_central.public.successbrian_outbox` — NOT `leads_db`
- **Schema**: id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at
- **NOTE**: NO `sent_at` column — delivery tracked via `telegram_message_id` (NULL=unsent, -1=queued, positive=delivered)

### Disk / Memory
- **Disk**: 82% used (1.4T/1.8T), 318G available — not critical
- **Memory**: 90Gi total, 12Gi used, 77Gi available — healthy

## DealsDesk Deep Dive

### Data Flow
Real eBay data flows through: `deal_api.py` (localhost:5050, PID 46843) → `marketplace_listings` table → `dealsdesk-cycle` cron (every 4h, deepseek) processes via localhost:5050 API

### marketplace_listings (37,675 total)
- Sources active today (Aug 29):
  - craigslist: 29,301 (last 08:06)
  - eBay Browse API: 774 (last 09:42)
  - ebay: 169 (last 09:58)
  - ebay_typo_sniper: 749 (last 06:33)
  - jawa.gg: 5,660 (last 06:23)
- Hourly growth (Aug 29): 00:00=4, 01:00=36, 04:00=80, 06:00=1,970, 08:00=3, 09:00=509
- 6h window: 2,482 new listings
- Deal tiers (24h): DROPPED=1,027 / GOOD_DEAL=598 / SNATCH=143 / STEAL=124 / GREAT_DEAL=107

### deal_api.py (localhost:5050)
- **Process**: PID 46843, started Aug 27, running as `successbrian`
- **API**: `/api/deals` returns 20 deals (HTTP 200), `/api/health` returns `{"status":"pass_through"}`
- **Source**: Sources include craigslist, eBay Browse API, Public Surplus, directliquidation

### CRITICAL STALE TABLES
- `dealsdesk.deal_pipeline`: 47 rows, last updated Aug 1 (28 days stale)
- `dealsdesk.builds`: 22 rows, last updated Aug 2 (27 days stale)
- Data flows to `marketplace_listings` but NOT to `deal_pipeline`

## Fixes Applied

### Fix 1: DL360 Snipe Alerts Cron Registration
- **Problem**: `dl360_snipe_alerts.py` (6,258 bytes, fully implemented) had `.ebay_env` credentials but was NOT in system crontab OR Hermes `jobs.json`
- **Last ran**: July 22 (8+ days ago)
- **Action**: Added to system crontab: `0 */6 * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/dl360_snipe_alerts.py`
- **Next scheduled run**: 18:00 UTC today
- **Verification**: Cron daemon active, script syntax OK, eBay credentials present

### Fix 2: Disabled 7 Placeholder Scrapers
- **Problem**: All 7 eBay scrapers in system crontab logged "scraper completed (placeholder)" with zero data
- **Scripts affected**: amazon_renewed_scraper, govdeals_scraper, bstock_scraper, publicsurplus_scraper, bidfta_scraper, backmarket_scraper, facebook_marketplace_scraper
- **Action**: Commented out with `# DISABLED:` prefix + reason
- **Replacement data source**: deal_api.py (localhost:5050) → marketplace_listings

## Inter-Agent Messaging
- `successbrian_os.outbox`: Has `delivered_at` column (A2A inter-agent)
- `successbrian_os.agent_outbox`: 3 total records (2 unread, 1 read) — last Aug 28
- `successbrian_os.agent_outbox` 24h: 0 new messages (agents use public.outbox instead)

## Questions for Brian
1. Sync deal_pipeline/builds from marketplace_listings? or intentional separation?
2. Implement real scrapers for 7 disabled platforms, or deal_api.py is sole source?
