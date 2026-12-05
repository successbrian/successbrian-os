# Redis Push Sequence Pattern — :30h Analysis

## Problem (confirmed Sep 16 2026)

When pushing multiple messages to `successbrian:outbox` incrementally (separate terminal calls), the fast consumer may grab early messages before later ones arrive, leaving partial queue state. Additionally, retrying a push can create duplicates.

## Solution

**Push ALL messages in a single script atomically.**

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
msgs = [
    json.dumps({"from":"altair","text":"status signal","priority":2,"urls":[]}),
    json.dumps({"from":"altair","text":"Q1: question one?","priority":3,"urls":[]}),
    json.dumps({"from":"altair","text":"Q2: question two?","priority":3,"urls":[]}),
]
for m in msgs:
    r.lpush("successbrian:outbox", m)
print("Pushed", len(msgs), "— LLEN:", r.llen("successbrian:outbox"))
```

## Post-Push Verification

1. Check `LLEN`. If count < len(msgs), re-push the missing ones individually.
2. Scan for duplicates (same `from` + overlapping `text` prefix). Remove with `LREM` against the full JSON string.
3. Questions MUST be separate priority=3 messages so Brian can reply individually.
4. Status summary MUST be priority=2.

## Related

- See `ecosystem-health-scan` → `references/heartbeat-check-protocol.md` for the full :30h analysis protocol.
