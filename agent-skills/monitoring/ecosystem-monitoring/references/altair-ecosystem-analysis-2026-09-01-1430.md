# Ecosystem Analysis — 2026-09-01 14:30 CDT

## Fixes Applied
- **deals-api.service crash loop FIXED**: `deal_api.py` had a stray `\n` line-continuation after an exception handler that created a duplicate `/health` branch with corrupted indentation. The duplicate block referenced `datetime.now()` but `datetime` was not imported. Removed stray lines, dedented block back into `do_GET`, added `from datetime import datetime`. Verified: syntax valid, `/health` handler count=1, service active, endpoints responding 200.
- **24 zombie gateways killed**: Stale `gateway run --replace` processes from Aug 31 pattern resurfaced (4 new ones spawned at 14:34-14:35). Killed all 4. Verified: `ps aux | grep 'gateway run --replace' | wc -l` = 0.
- **/tmp cleanup**: Removed 20G of old scout/clone directories older than 5 days. Disk freed from ~226G to 249G available (86% used).

## Status at 14:30
- **successbrian-svc**: UP, 243 delivered/hr, 0 unpicked, Redis queue depth 5 (in-flight)
- **Meghan**: 8,610 msg/24h, last message 14:35:54. Two root-owned processes still running (meghan_alpha.py PID 35394 ~25h, meghan_alpha_kilocode.py PID 35405 ~28h). Hermes gateway producing normally.
- **DealsDesk agent**: Rate-limited by eBay (streak 84, backing off 200-280s). marketplace_listings still growing via ebay_typo_sniper (74 listings/24h). deals-api.service now UP after crash loop fix.
- **AnythingLLM**: Port 3000 HTTP 200, `{"online":true}`
- **Disk**: 86% (249G free on 1.8T)
- **Memory**: 29Gi/90Gi used, 3.6Gi available, 58Gi buff/cache
- **Failed systemd units**: 0

## Questions Pushed
1. eBay rate limit streak 84 — rotate credential or wait it out? (priority=3)
2. Stale root-owned Meghan processes — kill or intentional fallback? (priority=3)

## Signals
- marketplace_listings: 154 created/24h, 45 STEAL + 33 SNATCH
- deal_api.service: healthy on 5050 after 10,949 crash-loop restarts
- eBay Browse API source: last write 09:20, still stale
- DealsDesk outbox: 4 summary messages/24h (last 08:05) — low but marketplace_listings confirms ingestion pipeline active
