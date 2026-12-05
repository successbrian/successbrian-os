# Brian Notification Windows — Aug 10, 2026

Brian only takes action when HOME and NOT at work. Notifications fire ONLY during these windows:

| Day | Time | Context |
|-----|------|---------|
| Mon | 4:25pm | Bus ride home |
| Tue | 4:25pm | Bus ride home |
| Wed | 7:00am | Morning off-day |
| Wed | 8:00pm | Idemia break |
| Thu | 8:00pm | Idemia break |
| Fri | 9:00pm | Post-work |
| Sat | — | No notifications |
| Sun | — | No notifications |

## Format Rules

- **ONE post per task** — never batch dump. Brian taps Reply on specific item.
- **Snippet-length only.** Bus ride is phone-only Telegram, no copy-paste possible.
- Brian responds "do #X" or "ignore #X" — agent executes.
- Bus ride = read-only + decisions. Heavy work waits for laptop (WFH days: Thu/Fri/Sat).

## Cron Architecture

5 separate cron jobs, each targeting a specific day/time window. All use `deliver: local` and call `send_tg.py` directly (not Hermes's built-in Telegram adapter — it conflicts with OpenClaw).

Delivery via: `python3 /home/successbrian/scripts/send_tg.py "message"`

See `agent-architecture/references/telegram-delivery-bridge.md` for the send-only pattern.

## Schema

`public.action_items`:
- `assigned_to` defaults to NULL (was 'brian' — FIXED Aug 10)
- `worker_type` column for routing to specific agent types (altair, dealsdesk, oliabo-lead, vera, etc.)
- `notified_at` column to prevent repeat pings
- Agents should specify `worker_type`, not `assigned_to = 'brian'`, unless truly Brian-only

## Trigger Query

```sql
SELECT id, description, priority, domain
FROM public.action_items
WHERE (assigned_to = 'brian' OR priority = 'now')
  AND status = 'pending'
  AND notified_at IS NULL
ORDER BY created_at DESC;
```

After notifying: `UPDATE action_items SET notified_at = NOW() WHERE id IN (...);`
