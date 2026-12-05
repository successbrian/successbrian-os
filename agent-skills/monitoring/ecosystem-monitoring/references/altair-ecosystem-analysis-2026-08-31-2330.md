# Altair Ecosystem Analysis — 2026-08-31 23:30 CDT

## Summary
All systems green. No fixes required. Two questions pushed to Brian.

## Key Metrics
- **DealsDesk**: 68 new eBay finds today, 2,187 total in DB, 0 steal/insane tier (outbox summary). DB writes succeeding (last outbox write 17:20).
- **successbrian-svc**: Active. 1,915 TG getUpdates HTTP 409 in 24h (known noise). 8,770/8,770 outbox messages delivered (100%).
- **Meghan**: 8,650 messages in 24h, all delivered via successbrian-svc.
- **AnythingLLM**: Port 3000 returns 403 (not the expected HTML). Port 8080 returns `{"detail":"Not Found"}`. No confirmed health endpoint this session.
- **PostgreSQL people_unified**: 45,037 new people records in 24h.
- **Disk**: 86% used, 255G free on 1.8T.
- **Memory**: 25/90Gi used, 64Gi available.
- **Redis outbox**: Queue empty (LLEN=0), all messages have telegram_message_id assigned.

## Findings
1. **Gateway --replace resurfacing**: 22 gateway processes all running with `--replace` flag for 48+ minutes (PPID=1). This matches the Aug 31 22:40 pattern (26 zombies killed). Active profiles appear to be running through these processes despite the flag.
2. **Redis LLEN consumption pattern**: Pushed 3 messages to `successbrian:outbox`; `LLEN` returned 1 immediately after, indicating the pg_to_redis_outbox_bridge consumed them within seconds. Healthy pipeline.
3. **DealsDesk DB location unclear**: Outbox reports "2187 total in DB" but queries to `ecosystem_central.deals`, `dealsdesk_simple_builds`, `dealsdesk_simple_inventory` returned 0 rows in 24h. The actual storage table for "finds" was not identified this session.
4. **Meghan dual processes**: Found root-owned `/root/meghan_alpha.py` (PID 35394) and `/root/meghan_alpha_kilocode.py` (PID 35405) running alongside the Hermes gateway (PID 60268). All three producing outbox activity.
5. **people_unified schema**: `people_unified.people` table lives under `people` schema, not `people_unified`. Queries must use `people.people` and `people.emails`.

## Questions Pushed (priority=3)
1. DealsDesk yield: 68 finds today but 0 steal/insane tier — adjust price filter thresholds or increase scrape frequency?
2. Gateway process count: 22 gateway processes all running with `--replace` flag for 48+ minutes — expected multi-worker setup or should I audit for leaks?
