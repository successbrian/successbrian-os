# DealsDesk ↔ successbrian Queue Integration

DealsDesk is the reference implementation for the successbrian Redis queue pattern.

## Outbound — Pushing Finds to Brian

In `dealsdesk_agent.py`, the `scan_cycle()` function calls `redis_send()` for every new Priority 1 find and batches Priority 2 finds when 3+ accumulate:

```python
def redis_send(text, priority=2, urls=None):
    import redis as redis_mod
    r = redis_mod.Redis(host="127.0.0.1", port=6379,
        password="RedisA2A2026SecurePass", decode_responses=True,
        socket_connect_timeout=3, socket_timeout=3)
    payload = json.dumps({
        "from": "dealsdesk",
        "text": text,
        "priority": priority,
        "urls": urls or [],
        "ts": datetime.utcnow().isoformat(),
    })
    r.lpush("successbrian:outbox", payload)
```

**Priority rules:**
- P1 finds → individual alerts (one LPUSH per find)
- P2 finds → batched alert when 3+ accumulate (one LPUSH with summary)
- P3 finds → logged to DB only, no alert

## Inbound — Polling for Brian's Replies

At the end of every main loop cycle (every 15 min), DealsDesk checks its inbox:

```python
def redis_check_inbox():
    import redis as redis_mod
    r = redis_mod.Redis(host="127.0.0.1", port=6379,
        password="RedisA2A2026SecurePass", decode_responses=True,
        socket_connect_timeout=3, socket_timeout=3)
    inbox_key = "successbrian:inbox:dealsdesk"
    msgs = r.lrange(inbox_key, 0, -1)
    if msgs:
        r.delete(inbox_key)  # atomic clear
        return [json.loads(m) for m in msgs]
    return []
```

Replies come as `{"from": "brian", "text": "...", "reply_to": "...", "ts": "..."}`.

## Design Choices

1. **Import redis inside functions** — not at module level. If Redis is temporarily down, the agent doesn't crash on startup. It just logs a warning and retries next cycle.
2. **Short timeouts (3s)** — fast failure, don't block the scan cycle.
3. **LRANGE + DELETE** — atomic clear-read pattern. Prevents processing the same message twice.
4. **No A2A fallback** — if Redis is down, the agent just logs and continues. No dual-path complexity.

## Daily Summary

The `daily_summary()` function sends end-of-day production stats via Redis:
```python
redis_send(
    f"Daily production: {stats['new_today']} new finds, "
    f"{stats['total_ebay']} total in DB, {stats['steals']} steal/insane tier",
    priority=2,
)
```
