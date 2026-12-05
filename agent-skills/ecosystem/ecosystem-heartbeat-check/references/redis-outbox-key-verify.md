# Redis Outbox Key Verification (Sep 18 2026)

## The Problem

Multiple skills reference DIFFERENT outbox key names. This session confirmed which one actually works:

| Key Name | Works? | Source |
|----------|--------|--------|
| `successbrian:outbox` | ✅ YES (confirmed Sep 18 10:47 CDT) | Push via Python to this key delivered to Brian |
| `altair:outbox` | ❓ UNVERIFIED | ecosystem-30min-analysis table row |

## Protocol

Before pushing, ALWAYS verify:

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)

# 1. Check which keys exist
keys = r.keys('*outbox*')
print(f"Found keys: {keys}")

# 2. Push to the confirmed-working key
msg = {"from":"altair","text":"signal","priority":N,"urls":[]}
r.lpush("successbrian:outbox", json.dumps(msg))

# 3. Verify push landed
print(f"LLEN: {r.llen('successbrian:outbox')}")

# 4. Check DB for delivery confirmation
# psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT id, telegram_message_id FROM successbrian_outbox ORDER BY created_at DESC LIMIT 3;"
```

## Resolution Needed

The `altair:outbox` vs `successbrian:outbox` conflict across skills needs Brian's decision in a foreground session. For now, use `successbrian:outbox` (verified working).
