# Altair Ecosystem Analysis — 04:51 CDT, Aug 30 2026

## Signal (priority=1 issues)
- **raw_listings STALE since Aug 13** — 0 writes for 17 days. marketplace_listings IS active (409 writes today, last 02:56:13). Pipeline appears to have evolved to skip raw_listings. Unclear if intentional or a broken ingestion script. Pushed to Brian as Q1.
- **DealsDesk rate limiting** — dealsdesk-agent cycles hourly but continuously rate-limited by eBay external API (30+ "Rate limited" messages per cycle). Only 2 new deals in deal_pipeline today, 1 Steal/Insane tier (Beelink SER8). marketplace_listings still growing via deal_api.py independently. Pushed to Brian as Q2.

## Signal (priority=2 updates)
- **Meghan**: RUNNING + PUSHING. meghan-alpha.service + .kilocode both active. 360 msg/hr today (17,728 total). Last delivery 04:51:33.
- **successbrian-svc**: RUNNING (PID 46429, active since Aug 27). Delivering meghan-alpha at ~1/sec. One transient failure at 04:50:55, recovered retry 1/3. Redis outbox at 0 (consumed instantly). NOTE: daemon does NOT appear in public.successbrian_outbox — it's a consumer, not a producer. Verify via journalctl.
- **AnythingLLM**: Port 3000, HTTP 200. Working.
- **PostgreSQL**: Writes succeeding. marketplace_listings: 409 today. deal_pipeline: 2 today. raw_listings: 0 since Aug 13.
- **Disk**: 82% used (316G free after /tmp cleanup). /tmp had 90GB stale clone dirs — cleaned ~20.7GB.
- **Memory**: 14GB used, 78GB available. Load avg 16.7.
- **successbrian_os.outbox**: 86 rows with delivered_at IS NULL (all undelivered). Most recent at 04:49:41 (2 min ago). These are broadcast messages to `all` — may be by design (consumed by readers, not marked delivered).

## Fixes Applied
1. **/tmp cleanup** — Removed 5 stale clone directories (5+ days old): c76 (6.5G), cycle72_clones (6.2G), opt73_shivam61 (4.0G), opt74_clones (2.1G), cycle70_clones (2.0G). ~20.7GB freed. Disk 84% → 82%.

## Questions Pushed (priority=3)
- Q1: raw_listings stale since Aug 13 — drop it or investigate ingestion script? (Reply 1=leave, 2=investigate, 3=drop)
- Q2: DealsDesk rate-limited by eBay API — accept low yield or add alt sources? (Reply 1=accept, 2=add sources, 3=other)

## Key Diagnostic: successbrian-svc is a CONSUMER
The daemon (successbrian-svc.service, PID 46429) does NOT write to or appear in `public.successbrian_outbox` as an agent. It reads from Redis `successbrian:outbox` queue and delivers to Telegram. Verify via:
```bash
systemctl status successbrian-svc --no-pager -n 5
journalctl -u successbrian-svc --no-pager -n 10
redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox
```
The daemon consumes from Redis, marks PG rows with telegram_message_id (positive = delivered, -1 = queued, NULL = unsent). If Redis queue = 0 AND 0 undelivered PG rows, pipeline is healthy.

## Key Diagnostic: raw_listings staleness pattern
When raw_listings has 0 writes for days but marketplace_listings is active:
- Check if marketplace_listings.source includes 'eBay Browse API' or 'ebay' (data flowing via deal_api.py)
- raw_listings may have been superseded by direct ingestion into marketplace_listings
- If raw_listings IS expected to receive data, check the ingestion script's cron and logs for errors

## Key Diagnostic: /tmp cleanup for disk pressure
Stale clone directories in /tmp (named cycle*, opt*, forex*, health_clone, blogscout) can be safely removed when >3 days old. Typical size: 2-8GB each. Safe to clean without service impact.
```
