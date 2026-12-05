# Altair Ecosystem Analysis — 2026-08-31 20:30 CDT

## Systems Checked

| System | Status | Key Metric |
|--------|--------|------------|
| DealsDesk | ⚠️ Slow | 3 finds in `flip_pipeline_deals` today (last at 13:02). `daily_deal_metrics` stale since Jul 10. |
| PostgreSQL | ✅ Healthy | people_unified INSERTs active, multiple enrichment workers running. |
| successbrian-svc | ⚠️ Conflict | 8,768/8,768 delivered (100%). 1,104 HTTP 409s in 24h — Hermes gateway + successbrian-svc dual polling. |
| Meghan (meghan-alpha) | ✅ Active | 8,645 outbox entries in 24h, 351 in last hour. |
| AnythingLLM | ✅ Healthy | Port 8080 returns `{"status":"healthy"}`. |
| Disk/Memory | ✅ Fine | Memory 27/90GB. Disk 86% used, 252GB free. |

## Fixes Applied

None — both issues require Brian's input before modifying:
- Telegram 409 is a shared-resource conflict between Hermes gateway and successbrian-svc
- DealsDesk cron may be intentionally paused

## Questions Pushed to Brian (priority=3)

1. **DealsDesk cron dormant** — `daily_deal_metrics` hasn't updated since Jul 10. Should I investigate and restart the cron, or is it intentionally paused?

2. **Telegram 409 conflict** — Both Hermes gateway (altair profile, telegram.enabled=true) and successbrian-svc are long-polling the same bot token. Which service should own Telegram polling?

## Technical Notes

- **flip_pipeline_deals** is the active flip tracking table (3 finds today, last at 13:02). Not to be confused with empty `flip_items` or `flip_pipeline_state`.
- **daily_deal_metrics** schema: `scan_date (date, UNIQUE)`, `steals_found`, `total_auctions_scanned`, `created_at`. Staleness = MAX(scan_date) >7 days old.
- **Telegram 409 root cause**: altair profile config has `telegram.enabled: true`, causing its Hermes gateway to poll `getUpdates` on the same bot token as successbrian-svc. Delivery unaffected because Telegram allows one poller through.
- **successbrian-svc** is systemd-managed (active since 17:36 today). Journal shows continuous "Delivered meghan-alpha" messages at message_id 133168-133180.
- **Meghan** is running as `meghan-alpha` agent name in public.successbrian_outbox (8,645 entries/24h). The Hermes gateway process is `hermes gateway run --profile meghan`.
- **Budget check**: `public.deal_desk_budget` shows starting_capital=$350, total_profit=$0, last_updated=Aug 5. Stale budget tracking.
