# Redis Queue Integration Pattern

**Problem:** Agents need to send messages to Brian's Telegram without direct bot tokens.

**Solution:** Use a shared Redis queue (`successbrian:outbox`) with a daemon (`successbrian-svc`) that:
1. Pops messages from Redis
2. Sends to Telegram via bot API
3. Records `telegram_message_id` in PostgreSQL for reply routing
4. Polls Telegram for replies, routes to `successbrian:inbox:<agent>`

## Agent Integration

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "agentname",
    "text": "message",
    "priority": 1,
    "urls": []
}))
```

## Reply Routing

- **Method 1:** Type `@agentname <message>` in Telegram → daemon routes to `successbrian:inbox:agentname`
- **Method 2:** Reply to a Telegram message → daemon looks up sender in PG table, routes reply

## Database Table

```sql
CREATE TABLE successbrian_outbox (
    id SERIAL PRIMARY KEY,
    agent TEXT NOT NULL,
    message_text TEXT NOT NULL,
    urls TEXT[],
    priority INTEGER DEFAULT 2,
    telegram_message_id BIGINT,
    telegram_chat_id TEXT,
    sent_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Daemon Flow

1. `blpop successbrian:outbox` → get message
2. Format for Telegram → send via `sendMessage` API
3. Record `telegram_message_id` in DB
4. `getUpdates` poll for replies
5. Match `reply_to_message.message_id` to DB record
6. Push to `successbrian:inbox:<agent>` Redis list

## Common Fixes

**Daemon not running:**
```bash
python3 ~/.local/bin/successbrian-svc &
# or
systemctl restart successbrian-svc
```

**Messages stuck in queue:**
```bash
redis-cli -a "RedisA2A2026SecurePass" LLEN successbrian:outbox
# Check if daemon is alive
pgrep -f successbrian-svc
```