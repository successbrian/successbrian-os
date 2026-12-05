# :30 Analysis Session Patterns (Sep 16 2026+)

Session-specific patterns discovered during the recurring :30-past-the-hour ecosystem analysis. Supplements `heartbeat-check-protocol.md` and `heartbeat-pitfalls-2026-09-16.md`.

## Dual-Agent Process Pattern

When `ps aux` shows BOTH a legacy agent process AND a newer-variant running simultaneously (e.g., `meghan` PID 5658 dormant since 06:30, `meghan-alpha` PID 27267 actively pushing 500+ msgs/day):
- The legacy process is a leftover — do NOT restart it
- Query outbox by BOTH agent names: `agent='meghan'` AND `agent='meghan-alpha'`
- Confirm active variant via `MAX(created_at)` per agent name in outbox
- Only the active variant matters for health assessment

## DealsDesk Outbox — Single Delivery Miss

A record with `telegram_message_id=-1` among many positive IDs is a transient delivery miss, NOT a systemic failure. Do NOT escalate a single -1. Only escalate if multiple recent records (same agent, last hour) all have -1, or if successbrian-svc daemon is down.

## Redis Outbox Push — Verified Pattern

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({"from":"altair","text":"signal","priority":N,"urls":[]}))
```
- Priority 2: one-line status signal (not raw data)
- Priority 3: one question per message, single-reply answerable
- Verify: `r.llen('successbrian:outbox')` should drop to 0 quickly (consumer picks up)

## Resource Baseline (Sep 16 2026)

Normal K11-Alpha operating ranges for the :30 check:
- Disk: 61% used, 683G free (1.8T volume) — normal
- Memory: 32/90GB used, 57GB available — normal
- Load avg: 10+ on 90GB RAM with all agents running — elevated but expected under full load
- AnythingLLM health: port 3000, returns 200 (HTML body, not JSON) — normal
