# Outbox Bridge Architecture

## Two Bridges, Two Tables, One Redis Queue

```
public.successbrian_outbox  ──┐
                               ├──► Redis: successbrian:outbox ──► successbrian-svc ──► Telegram
successbrian_os.agent_outbox ──┘
```

### Bridge 1: pg_outbox_bridge.py (systemd)
- **Unit**: `pg-outbox-bridge.service` (PID 22400 as of Aug 30 13:35)
- **Table**: `successbrian_os.agent_outbox` — columns: `id, sender, recipient, msg_type, subject, body, payload, priority, status, created_at`
- **Tracking**: `delivered_at` — NULL = unprocessed, timestamp = pushed to Redis
- **Flow**: Reads `delivered_at IS NULL` → pushes JSON to Redis → sets `delivered_at = NOW()`
- **Primary path** for meghan-alpha messages (8,261/24h), sbos-watcher, lyra, etc.

### Bridge 2: pg_to_redis_outbox_bridge.py (was background process)
- **Unit**: Originally none (plain `python3 script.py &`). **Since Aug 30 13:35**: `pg-to-redis-outbox-bridge.service` (systemd, auto-restart)
- **Table**: `public.successbrian_outbox` — columns: `id, agent, message_text, priority, telegram_message_id, created_at, ...`
- **Tracking**: `telegram_message_id` — NULL = unprocessed, -1 = queued to Redis, >0 = delivered to Telegram
- **Flow**: Reads `telegram_message_id IS NULL` → pushes JSON to Redis → sets `telegram_message_id = -1`
- **Handles** altair summaries, dealsdesk daily reports, other public-schema outbox messages

### Triage Checklist

```
redis-cli -a RedisA2A2026SecurePass llen successbrian:outbox
# = 0 → queue draining, healthy
# > 0 → messages backed up, check which bridge is producing them

SELECT COUNT(*) FROM public.successbrian_outbox WHERE telegram_message_id IS NULL;
# = 0 → bridge 2 healthy
# > 0 → start/restart pg-to-redis-outbox-bridge.service

SELECT COUNT(*) FROM successbrian_os.agent_outbox WHERE delivered_at IS NULL;
# = 0 → bridge 1 healthy
# > 0 → restart pg-outbox-bridge.service

journalctl -u successbrian-svc --no-pager -n 5
# Confirms daemon is consuming from Redis and delivering to Telegram
```

### Failure Mode: Missing Bridge

If `pg_to_redis_outbox_bridge.py` is not running:
- `public.successbrian_outbox` accumulates messages with `telegram_message_id IS NULL` at ~120/hr
- Redis queue stays at 0 (bridge 1 still feeds it)
- successbrian-svc still delivers messages from Redis (from bridge 1)
- The failure is **invisible** from the Redis queue depth or sbos outbox
- **Detection**: direct query `SELECT COUNT(*) FROM public.successbrian_outbox WHERE telegram_message_id IS NULL`

### Recovery for pg_to_redis bridge

If the systemd unit is not available, start manually:
```bash
cd /home/successbrian/scripts && python3 pg_to_redis_outbox_bridge.py &
```
Or use the systemd unit (preferred):
```bash
systemctl start pg-to-redis-outbox-bridge.service
systemctl enable pg-to-redis-outbox-bridge.service  # persist across reboots
```