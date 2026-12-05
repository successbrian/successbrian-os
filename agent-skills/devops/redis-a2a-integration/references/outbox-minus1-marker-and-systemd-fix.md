# Outbox -1 Marker Semantics + successbrian-svc Systemd Fix (Sep 1, 2026)

## Problem 1: Misinterpreting `telegram_message_id = -1` as a failure

During the :30 analysis, the outbox showed ~33% of records with `telegram_message_id = -1`. Initial interpretation: "33% of messages failed to deliver."

**Actual meaning:** -1 is a **bridge-internal sentinel** set by `pg_to_redis_outbox_bridge.py`, meaning "I have moved this from PostgreSQL to Redis; the Telegram daemon will pick it up within seconds." It prevents the bridge from re-processing the same row on its next poll.

**Verification:**
```sql
-- 24h stats on 2026-09-01
SELECT COUNT(*) FILTER (WHERE telegram_message_id > 0) AS delivered,   -- 5,902
       COUNT(*) FILTER (WHERE telegram_message_id = -1) AS queued_for_tg, -- ~120
       COUNT(*) FILTER (WHERE telegram_message_id IS NULL) AS unprocessed -- 0
FROM public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours';
```

The correct delivery metric is `telegram_message_id > 0`, not `!= -1`.

## Problem 2: successbrian-svc running as manual process, not systemd service

**Symptom:** `systemctl --user status successbrian-svc` showed `inactive (dead)`, but `ps aux` showed the process running with PID 63372, started at 08:39.

**Root cause:** The service was killed at 02:53 (Telegram 409 conflict loop) and restarted manually at 08:39, bypassing systemd. The unit was `loaded` but `disabled` — no auto-restart on boot or crash.

**Fix applied:**
```bash
systemctl --user enable successbrian-svc   # register for auto-restart
# Output: Created symlink → default.target.wants/successbrian-svc.service
```

**Detection pattern for future sessions:**
```bash
# Cross-reference systemd state with process list
systemctl --user status successbrian-svc    # shows "inactive (dead)"?
ps aux | grep successbrian-svc | grep -v grep  # but process exists?
ps -p <PID> -o lstart                       # started AFTER service death?
```

## Questions pushed to Brian

1. Are all Telegram messages arriving? (Meghan pushes ~8,600/day — any gaps on Brian's end?)
2. Want error logging added to successbrian-svc? (~15 min job to log actual Telegram API error codes instead of silent re-queues)
