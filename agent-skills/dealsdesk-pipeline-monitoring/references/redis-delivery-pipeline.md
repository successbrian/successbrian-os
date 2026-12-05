# Redis Delivery Pipeline Facts (relevant for DealsDesk)

## Critical Detail for DealsDesk Monitoring
When checking DealsDesk pipeline health, remember that the `successbrian:outbox` Redis key **must be a LIST**, not a STREAM. This is the Telegram delivery queue used by:
- `pg_to_redis_outbox_bridge.py` (LPUSH from PostgreSQL)
- `successbrian-svc` (BLPOP/LPOP to Telegram)

If this key is accidentally a STREAM (from using XADD), both services will fail with WRONGTYPE errors and messages will pile up in PostgreSQL with `telegram_message_id = -1`.

See the full reference in the ecosystem-monitoring skill for fix procedures.