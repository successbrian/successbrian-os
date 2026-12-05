# Redis Delivery Pipeline Facts (learned 2026-09-05)

## Critical Infrastructure Detail
The `successbrian:outbox` Redis key is the **Telegram delivery queue** for the successbrian-svc service. It must be a **Redis LIST**, not a STREAM.

## Expected Operations
- **pg_to_redis_outbox_bridge.py**: Uses `LPUSH successbrian:outbox <JSON payload>` to queue messages from PostgreSQL
- **successbrian-svc**: Uses `BLPOP successbrian:outbox` (with timeout) then `LPOP` (up to 4 more) to batch-process messages for Telegram delivery

## How Corruption Occurred (Sep 5 2026)
Incorrect advice in the `dealsdesk-pipeline-monitoring` skill directed users to use `XADD` (which creates a STREAM) instead of `LPUSH`. This converted the key type from LIST to STREAM, breaking both services.

## Symptoms of Corruption
- `successbrian-svc` logs: `[successbrian] Redis pop failed: WRONGTYPE Operation against a key holding the wrong kind of value`
- `pg_to_redis_outbox_bridge` continues to log "Queued from <agent>" but nothing delivers to Telegram
- Messages accumulate in `public.successbrian_outbox` with `telegram_message_id = -1` (queued for Redis) but never sent
- Redis `TYPE successbrian:outbox` returns `stream` instead of `list`

## Fix Procedure
1. **Verify key type**:
   ```bash
   redis-cli -a RedisA2A2026SecurePass TYPE successbrian:outbox
   ```

2. **If STREAM, convert back to LIST**:
   ```bash
   # Method 1: Drain stream entries and push to list (preserves order)
   redis-cli -a RedisA2A2026SecurePass XREAD COUNT 1000 STREAMS successbrian:outbox 0 > /tmp/stream_dump.txt
   redis-cli -a RedisA2A2026SecurePass DEL successbrian:outbox
   # Reverse the dump to maintain chronological order when pushing to list
   tac /tmp/stream_dump.txt | while IFS= read -r line; do
     # Extract just the JSON payload (skip stream ID)
     payload=$(echo "$line" | sed 's/^[^,]*, //')
     redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox "$payload"
   done

   # Method 2: Simpler - delete key and let bridge repopulate (if PG has backlog)
   redis-cli -a RedisA2A2026SecurePass DEL successbrian:outbox
   ```

3. **Restart services**:
   ```bash
   systemctl restart pg-to-redis-outbox-bridge successbrian-svc
   ```

4. **Verify fix**:
   ```bash
   # Should show decreasing length as svc delivers messages
   redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox
   
   # Should show successful deliveries in logs
   journalctl -u successbrian-svc -f
   ```

## Prevention
- **Always use `LPUSH` for `successbrian:outbox`** - never `XADD`
- **Check skill advice**: The `dealsdesk-pipeline-monitoring` skill was corrected on 2026-09-05 to remove misleading `XADD` guidance
- **Monitoring check**: Include `redis-cli TYPE successbrian:outbox` in ecosystem health checks

## Related Systems
- **PostgreSQL table**: `public.successbrian_outbox` (source of truth)
- **Bridge service**: `pg-to-redis-outbox-bridge.service` (PG → Redis)
- **Delivery service**: `successbrian-svc.service` (Redis → Telegram)
- **Monitoring skill**: `ecosystem-monitoring` (health checks)