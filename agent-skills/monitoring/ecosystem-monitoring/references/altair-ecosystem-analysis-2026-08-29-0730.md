# Altair Ecosystem Analysis - 2026-08-29 (07:30 CDT) — :30 Past Hour Check

## Summary
- **Load Average**: 41.87 on 16 cores (261%) — **CRITICAL**. Two ollama llama-servers consuming 536% CPU combined.
- **DealsDesk**: 1,156 new marketplace_listings in last 24h. But deal_pipeline: 0 new (47 total, last Aug 1). daily_deal_metrics: NOT UPDATED since Jul 10. Pipeline not populating from listings.
- **PostgreSQL**: Writes healthy — marketplace_listings 1,156/24h, people_unified heavy INSERT activity.
- **successbrian-svc**: ACTIVE, delivered 15+ msgs to meghan-alpha in last 2 min (msg_id 118273-118287).
- **pg_to_redis_outbox_bridge**: Queue drained (0 NULL telegram_message_id).
- **AnythingLLM**: Port 3001 responding 200 with `{"online":true}`.
- **Disk**: 81% (342G free of 1.8T). **Memory**: 61G available of 90G. **Swap**: 186G free of 201G.

## Critical Corrections from Past Assumptions
- AnythingLLM API port is **3001** (not 8888). `/api/ping` returns `{"online":true}`. Port 8888 = SearXNG.
- Outbox delivery tracking: `telegram_message_id` values — `NULL` = unsent, `-1` = queued for Telegram (by pg_to_redis_outbox_bridge), positive = delivered with actual Telegram message_id. No `sent_at` column.
- DealsDesk cron jobs in `/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json` (not in system crontab).
- Meghan's brian_decisions table has 0 records — decisions may be Telegram-only.

## Ollama Servers (Major CPU Consumers)
| PID | Port | Profile | CPU% | RAM | Model |
|-----|------|---------|------|-----|-------|
| 23367 | 35491 | DealsDesk | 320% | 5.0GB | sha256-2bada8a7... (4096 ctx) |
| 21686 | 44503 | Unknown | 216% | 1.0GB | sha256-183715c4... (32768 ctx) |

Both healthy (`/health` = ok, models loaded via `/v1/models`). Combined 536% CPU = 33% of total 16-core capacity.

## Commands Used This Session
```bash
# Outbox query (ecosystem_central, NOT leads_db)
psql -d ecosystem_central -c "SELECT count(*) as null_telegram_count FROM public.successbrian_outbox WHERE telegram_message_id IS NULL;"

# AnythingLLM health (port 3001)
curl -s http://localhost:3001/api/ping

# Redis queue check
redis-cli -a "RedisA2A2026SecurePass" llen "successbrian:outbox"

# successbrian-svc recent logs
journalctl -u successbrian-svc --since "1 hour ago" -n 30

# DealsDesk cron jobs
cat /home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json | head -100

# Marketplace listings count
psql -d ecosystem_central -c "SELECT count(*) as total, count(*) FILTER (WHERE created_at >= now() - interval '24 hours') as last_24h FROM public.marketplace_listings;"

# DealsDesk deal_pipeline
psql -d ecosystem_central -c "SELECT count(*) as total, count(*) FILTER (WHERE created_at >= now() - interval '24 hours') as last_24h FROM dealsdesk.deal_pipeline;"

# Load & processes
uptime && ps aux --sort=-%cpu | head -20

# Ollama health checks
curl -s http://localhost:35491/health && curl -s http://localhost:35491/v1/models
curl -s http://localhost:44503/health && curl -s http://localhost:44503/v1/models

# Push to Redis queue (5 messages: 1 critical, 2 status, 2 questions)
python3 -c "
import redis, json
r = redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True)
# ... push messages
"
```

## Questions Pushed to Brian (Priority 3)
1. **Ollama consolidation**: Two llama-servers burning 536% CPU. Can we consolidate, reduce context/batch, or schedule inference windows?
2. **Meghan decisions**: brian_decisions table has 0 records. Expected (Telegram-only) or should decisions persist for audit trail?

## Next Actions (Next Hour)
- Watch for Brian's replies to the two questions
- Re-check load average after any potential ollama changes
- Verify DealsDesk daily job at 12:00 CDT writes to daily_deal_metrics