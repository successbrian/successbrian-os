# Router-Alive Verification Procedure

**Purpose**: When outbox messages are stuck, determine whether the telegram router is actually down despite reporting alive.

**Background**: The `outbox-freshness` agent reports `router_alive: true` in its JSON body even when the `telegram-router` systemd unit is **inactive**. This has been confirmed FALSE on Sep 16, Sep 17, and Sep 18 2026 (3/3 false positives). All outbox messages were stuck each time.

## Verification Steps (in order)

1. **Check undelivered count** (authoritative):
   ```sql
   SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;
   ```
   If > 0, messages are stuck regardless of router_alive flag.

2. **Check systemd unit status** (ground truth):
   ```bash
   systemctl is-active telegram-router
   ```
   If `inactive`, the router is down regardless of what outbox-freshness reports.

3. **Check process directly**:
   ```bash
   ps aux | grep telegram-router | grep -v grep
   ```

4. **Read router_alive from outbox body** (secondary, unreliable):
   ```sql
   SELECT body::json->>'router_alive' as router_alive,
          body::json->>'stuck_messages' as stuck,
          body::json->>'recent_messages' as recent
   FROM successbrian_os.outbox
   WHERE source_agent = 'outbox-freshness'
   ORDER BY created_at DESC LIMIT 1;
   ```

## If Router Is Down

```bash
systemctl restart telegram-router
# Then re-check:
systemctl is-active telegram-router
SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;
```

The undelivered count should drain within minutes after restart.

## If Router Restarts But Messages Still Stuck

- Check `systemctl status telegram-router` for errors
- Check if router process exists but message dispatch is blocked (Sep 17 pattern: router_alive:true + 221 stuck messages + process not running — different from process-running-but-blocked)
- File a SBOS-watcher alert for manual investigation

## Key Lesson

**True health signal = undelivered count, NOT router_alive flag.**
The flag has been wrong 3/3 times documented. Always trust the database count.
