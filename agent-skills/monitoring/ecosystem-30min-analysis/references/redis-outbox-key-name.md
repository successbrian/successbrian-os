# Redis Outbox Key Name

## Confirmed: `altair:outbox` (NOT `successbrian:outbox`)

**Date confirmed**: Sep 18 2026 06:47 CDT

**How discovered**: Pushed to `successbrian:outbox` (wrong key, per old skill doc) — Python lpush silently succeeded but queue appeared empty. Discovered actual key via `redis-cli -a 'RedisA2A2026SecurePass' KEYS '*'`.

**Correct list name**: `altair:outbox`

**Verification command**:
```
redis-cli -a 'RedisA2A2026SecurePass' KEYS '*outbox*'
redis-cli -a 'RedisA2A2026SecurePass' LLEN altair:outbox
```

**Pitfall**: Python `r.lpush()` auto-creates non-existent keys. Pushing to a typo key succeeds with no error, making delivery verification critical. Always `LLEN` after push.

**Pushed in session**: 2 messages (priority 2 status, priority 3 question) verified in queue after push.
