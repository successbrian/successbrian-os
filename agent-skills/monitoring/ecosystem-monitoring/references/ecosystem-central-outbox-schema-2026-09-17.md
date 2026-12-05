# Ecosystem Central Outbox Schema and Redis Queue Pattern (Sep 17 2026)

## Successbrian Outbox Schema (ecosystem_central.public)

### Table Schema (confirmed Sep 17 2026)
- **Table**: `successbrian_outbox`
- **Database**: `ecosystem_central` (NOT altair)
- **Columns**:
  - `id` (bigint, PK)
  - `agent` (text)
  - `message_text` (text)
  - `urls` (text)
  - `priority` (integer)
  - `telegram_message_id` (bigint, nullable)
  - `telegram_chat_id` (bigint, nullable)
  - `created_at` (timestamp with time zone)

### Critical Notes
- **No `status` column** - delivery status is determined by `telegram_message_id IS NOT NULL`
- **No `payload` column** - message text is in `message_text`
- **Delivery verification**: `telegram_message_id IS NOT NULL` means message was delivered
- **Delivery timing**: Messages appear in outbox ~2-5 minutes before delivery

## Redis Queue Pattern

### Redis Queue Structure
- **Key**: `successbrian:outbox` (LIST type)
- **Direction**: Messages flow from PostgreSQL → Redis → Telegram (successbrian-svc)
- **Redis command**: `LPUSH successbrian:outbox <json_payload>`

### Critical Process Flow
1. **PostgreSQL → Redis**: `pg_to_redis_outbox_bridge.py` uses `LPUSH` to queue messages
2. **Redis → Telegram**: `successbrian-svc` uses `BLPOP` (with timeout) then `LPOP` to batch-process messages
3. **Delivery verification**: Success occurs when `telegram_message_id` is set (not when message appears in Redis)

## Critical Lessons from Sep 17 2026 Session

### 1. Schema Discovery is Essential
- **Location**: `successbrian_outbox` lives in `ecosystem_central.public`, NOT `altair`
- **Schema mismatch**: `altair` DB has no outbox table - must query `ecosystem_central`
- **Column reality**: `message_text` (not `text`/`content`) and `telegram_message_id` (not `sent_at`)

### 2. Redis Queue Consumption Pattern
- **Daemon behavior**: `successbrian-svc` processes messages in batches (BLPOP + LPOP)
- **Consumption speed**: Messages can be consumed in <1 second, so `LLEN` may show 0 even when delivery is happening
- **Ground truth**: PostgreSQL `successbrian_outbox` is the source of truth for delivery status

### 3. pgBouncer Systemd Unit Gap
- **Issue**: `pgbouncer` process runs on port 6432, but systemd unit file is missing from `/etc/systemd/system/`
- **Symptom**: `systemctl status pgbouncer` shows "inactive (failed)" while `ss -ltnp | grep 6432` shows LISTEN
- **Fix**: Create proper systemd unit file

### 4. Successbrian-svc SSL Errors
- **Pattern**: "PG record: SSL connection has been closed unexpectedly" appears 2x today (04:49, 06:30 CDT)
- **Recovery**: Service automatically recovers and continues delivery
- **Recommendation**: Restart service to clear connection pool and prevent accumulation

### 5. Cron Job Restrictions
- **No execute_code**: Use `terminal` + `psql` for all DB operations
- **Redis queue verification**: Always check PostgreSQL outbox as primary source
- **Redis queue pattern**: Write to file → run Python script → verify with psql