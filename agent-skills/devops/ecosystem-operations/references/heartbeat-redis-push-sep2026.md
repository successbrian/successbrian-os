# :30 Heartbeat Redis Push Pattern (Sep 2026)

Every :30 heartbeat pushes findings to `successbrian:outbox` via Redis before the final response.

## Connection

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
```

## Push a status summary (priority=2)

```python
msg = json.dumps({
    "from": "altair",
    "text": "<CONCISE SIGNAL — NOT raw data>",
    "priority": 2,
    "urls": []
})
r.lpush("successbrian:outbox", msg)
```

## Push each question separately (priority=3)

```python
msg = json.dumps({
    "from": "altair",
    "text": "Q<n>: <ONE answerable question>",
    "priority": 3,
    "urls": []
})
r.lpush("successbrian:outbox", msg)
```

**Rules:**
- ONE question per message — Brian replies individually
- Each question must be answerable with a single reply
- Never combine questions into one message
- Questions are ALWAYS priority=3; status summary is priority=2

## Verify (after pushing all messages)

```bash
python3 -c "
import redis, json
r = redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True)
for i in range(r.llen('successbrian:outbox')):
    m = json.loads(r.lindex('successbrian:outbox', i))
    print(f'[{i}] p={m[\"priority\"]} :: {m[\"text\"][:100]}')
"
```

## Signal vs Data

Brian reads the REDUCED signal, not raw query output. Translate:
- Raw counts → "active / stalled / healthy" + key numbers
- Multi-system checks → bullet points, not paragraphs
- Uncertainty → separate priority=3 question, not hedged prose
