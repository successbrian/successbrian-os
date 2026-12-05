# SBOS Status Beats via Redis Outbox

## Integration Pattern
The SBOS 24-hour monitor (sbos-24hr-monitor) should push status beats to the `successbrian:outbox` Redis queue, following the same pattern as ecosystem-monitoring:

```bash
redis-cli -a 'RedisA2A2026SecurePass' lpush "successbrian:outbox" \
  '{"from":"altair","text":"[STATUS] ...","priority":2,"urls":[]}'
```

## Priority Classification
- **1=Issue** — Critical blockers (service down, queue empty, critical rate drop)
- **2=Update** — Needs attention but not blocking (low queue depth, degraded metrics)
- **3=Question** — Open questions for human input (answer one at a time)

## Message Flow
```
Spot Check → Self-Heal → Status Beat → Redis Outbox → Altair → Telegram
```

This keeps all health events visible to Altair's outbox consumer in a single ordered queue.

## Session: 2026-09-16
Learned during :30 ecosystem analysis:
- 4 messages pushed to outbox in a single redis-cli call (status + P1 + 2 questions)
- Each question pushed as separate message with priority=3
- Questions must be answerable individually