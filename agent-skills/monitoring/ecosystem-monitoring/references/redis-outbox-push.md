# Redis Outbox Push Pattern

## Standard Pattern
Push status beats and alerts to the `successbrian:outbox` queue for delivery to Brian via Telegram.

```bash
redis-cli -a 'RedisA2A2026SecurePass' lpush "successbrian:outbox" '{"from":"altair","text":"[STATUS] ...","priority":2,"urls":[]}'
```

Multiple messages can be pushed in a single command:
```bash
redis-cli -a 'RedisA2A2026SecurePass' lpush "successbrian:outbox" '{"from":"altair","text":"msg1"}' '{"from":"altair","text":"msg2"}'
```

## Priority Levels
- **1 = Issue** — Critical blocker requiring immediate attention (service down, queue empty, critical rate drop)
- **2 = Update** — Needs attention but not blocking (low queue depth, degraded metrics, routine status beat)
- **3 = Question** — Open question for human input (must be answerable with a single reply; dispatch one at a time)

## Message Format
```json
{
  "from": "altair",
  "text": "[ALTair :30 CHECK] STATUS BEAT:\nDealsDesk: 13 new eBay finds...",
  "priority": 2,
  "urls": []
}
```

## Dispatch Rules for Questions
1. Push each question as a SEPARATE message to the queue
2. Questions must be answerable with a single reply
3. Use priority=3 for questions
4. Push one at a time so Brian can reply individually

## Learned: 2026-09-16
- The :30 analysis cron job should push status beats with priority=2
- Priority 1 alerts go first, then status, then questions
- Questions are pushed one at a time in sequence after the status update