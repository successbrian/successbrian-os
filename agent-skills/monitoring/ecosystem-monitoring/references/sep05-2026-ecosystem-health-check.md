# Ecosystem Health Check — Sep 5, 2026 (:30 Past Hour Scan)

## Scan Results

| System | Status | Detail |
|--------|--------|--------|
| DealsDesk | ✅ | 8 new eBay finds (last 2026-09-04 23:14) |
| PostgreSQL | ✅ | 16/main online, writes active |
| successbrian-svc | ✅ | Running (PID 40757), Redis queue 0 (caught up) |
| Meghan (meghan-alpha) | ✅ | 759 msgs/24h, decisions every ~5 min |
| AnythingLLM | ✅ | Port 8082 healthy (200 /health) |
| Disk | ✅ | 63% used, 659G free, /tmp 94G |
| Load | ⚠️ | 42.36 on 16 CPUs (elevated, functional) |
| Memory | ✅ | 42G available / 90G total |
| DeepSeek | ❌ | HTTP 401 auth_failed, free fallbacks active |

## Key Operational Learnings

### successbrian-svc Daemon Check
- **Redis queue length = 0** means caught up and delivering
- Bridge (`pg-to-redis-outbox-bridge.service`) actively queuing messages
- Logs show: `Marked 1 messages as queued for Telegram` and `Queued from meghan-alpha`
- If queue > 0 and growing → daemon stuck or Telegram API issues

### Meghan Agent Identity
- In `successbrian_outbox`, Meghan appears as **`meghan-alpha`** (not `meghan`)
- Legacy `meghan` agent last seen 2026-08-22 (14 days ago)
- `meghan-alpha` producing 759 messages/24h with decisions every ~5 minutes
- Query pattern: `WHERE agent = 'meghan-alpha'`

### AnythingLLM Port
- Running on **port 8082** (not 3030 as commonly assumed)
- Health endpoint: `http://localhost:8082/api/v1/health` returns 200
- Process: `node /home/successbrian/anything-llm/server/index.js` (PID 20368)

### pg-to-redis Bridge
- Service: `pg-to-redis-outbox-bridge.service` (active, running)
- PID 44486, running since Sep 2
- Polls `successbrian_outbox` and pushes to Redis `successbrian:outbox`
- Delivers to Telegram via `successbrian-svc`

### System Load Context
- Load 42.36 on 16 CPUs = 2.6x (elevated but functional)
- Top consumers: postgres memory_writer connections (idle-in-transaction), 2 ollama inference servers, playwright scrapers
- PgBouncer installed but connection pooling not fully utilized
- **Decision point**: Throttle scraper parallelism vs investigate pooling

### DeepSeek Failure Mode
- HTTP 401 (auth_failed) — **NOT** 402 (insufficient balance)
- Free fallback chain holding: kilo-auto/free, nemotron-3.5-lightning:free, minimax/m3:free
- Watchdog script monitors for 402 cascade only — misses 401
- See `llm-fallback-provider-monitor/references/sep05-2026-deepseek-401-auth-failure.md`

## Redis Queue Push Pattern (Priority Levels)
```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)

# Priority 1: Issues requiring immediate attention
r.lpush("successbrian:outbox", json.dumps({"from":"altair","text":"...","priority":1,"urls":[]}))

# Priority 2: Status updates
r.lpush("successbrian:outbox", json.dumps({"from":"altair","text":"...","priority":2,"urls":[]}))

# Priority 3: Questions for Brian (push ONE at a time for individual replies)
r.lpush("successbrian:outbox", json.dumps({"from":"altair","text":"...","priority":3,"urls":[]}))
```

## Query Patterns for Next Scan
```sql
-- DealsDesk 24h finds
SELECT COUNT(*) FROM successbrian_outbox WHERE agent = 'dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';

-- Svc delivery status
SELECT COUNT(*) as total, COUNT(telegram_message_id) as delivered FROM successbrian_outbox WHERE agent = 'successbrian-svc' AND created_at >= NOW() - INTERVAL '24 hours';

-- Meghan activity
SELECT COUNT(*) FROM successbrian_outbox WHERE agent = 'meghan-alpha' AND created_at >= NOW() - INTERVAL '24 hours';

-- All agents 24h
SELECT agent, COUNT(*) as cnt, MAX(created_at) as last_seen FROM successbrian_outbox WHERE created_at >= NOW() - INTERVAL '24 hours' GROUP BY agent;
```