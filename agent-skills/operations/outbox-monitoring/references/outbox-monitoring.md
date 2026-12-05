# Outbox Monitoring — Verified Notes

## Database Location
- `successbrian_outbox` lives in **`ecosystem_central`** database, schema `public`
- `altair` database does NOT contain this table (cross-database references fail)

## Verified Service Names
- `successbrian-svc` — Redis to Telegram delivery + reply routing
- `hermes-gateway-enrichment-people.service` — Enrichment-People specialist
- `dealsdesk-agent.service` — DealsDesk agent
- `gamma-worker.service` — High-volume task worker

## Verified Queries
```sql
-- DealsDesk outbox count (24h)
SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox
WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';

-- Last DealsDesk write timestamp
SELECT MAX(created_at) FROM ecosystem_central.public.successbrian_outbox
WHERE agent='dealsdesk';

-- Delivery rate
SELECT COUNT(*) AS total, COUNT(telegram_message_id) AS delivered
FROM ecosystem_central.public.successbrian_outbox
WHERE created_at >= NOW() - INTERVAL '24 hours';

-- Meghan activity
SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox
WHERE agent='meghan' AND created_at >= NOW() - INTERVAL '24 hours';

-- Stuck messages (never delivered)
SELECT COUNT(*) AS stuck FROM ecosystem_central.public.successbrian_outbox
WHERE telegram_message_id IS NULL AND created_at < NOW() - INTERVAL '2 hours';
```

## Resource Checks
- AnythingLLM API: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/api/health`
- Memory: use `free -h | grep MemAvailable` — `free` column alone is misleading due to cache
- Redis: `redis-cli -a RedisA2A2026SecurePass --no-auth-warning ping`

## Redis Push
```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({"from":"altair","text":"...","priority":1,"urls":[]}))
```

## Session Learnings
- Outbox delivery rate was 100% (127/127) — healthy
- Meghan had low activity (4 msgs/24h) vs DealsDesk (13) — flagged as decision point
- DealsDesk had only 2 new eBay listings — flagged as decision point
- All services were active; no fixes needed