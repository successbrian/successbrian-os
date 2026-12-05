# Redis Inbox → A2A Hub Bridge — Built Jul 20, 2026

## The Problem (Fixed)

When Brian replies to a Telegram message from any agent, the `successbrian-svc` daemon writes the reply to `successbrian:inbox:<agent>` in Redis. **Before Jul 20, nothing read from this Redis queue and forwarded to the A2A hub.** This meant agents registered on the A2A hub never saw Brian's replies.

## The Fix

A dedicated bridge daemon (`/home/successbrian/scripts/redis-inbox-a2a-bridge.py`) now:

1. Polls Redis every 3 seconds for `successbrian:inbox:*` keys
2. Maps short agent names (meghan → meghan-alpha) to A2A hub agent IDs
3. Forwards each message to the A2A hub via `message/send` with the correct payload format
4. Atomic read-and-clear pattern (prevents duplicate delivery)

## Architecture (Working)

```
Brian replies on Telegram
  → successbrian-svc catches reply
  → Writes to Redis: successbrian:inbox:<agent>
  → redis-inbox-a2a-bridge.py polls every 3s
  → Forwards to A2A hub via message/send (with payload dict)
  → Agent polls A2A hub, receives reply
```

## Agent Name Mapping

| Redis inbox key suffix | A2A hub agent ID |
|------------------------|------------------|
| `meghan` | `meghan-alpha` |
| `altair` | `altair` |
| `dealsdesk` | `dealsdesk` |
| `lyra` | `lyra` |
| `vera` | `vera` |
| `oliabo-atlanta` | `oliabo-atlanta` |
| `oliabo-chicago` | `oliabo-chicago` |
| `oliabo-edina` | `oliabo-edina` |
| `oliabo-mankato` | `oliabo-mankato` |
| `oliabo-nashville` | `oliabo-nashville` |
| `oliabo-rochester` | `oliabo-rochester-scout` |
| `oliabo-worthington` | `oliabo-worthington` |
| `oliabo-drjerry` | `oliabo-drjerry-zoom` |
| `real-estate` | `real-estate-lead` |

## Critical Detail — A2A Payload Format

The A2A hub's `message/send` requires a `payload` dict, NOT just a flat `message` string:

```python
# CORRECT — includes payload dict
result = a2a_rpc("message/send", {
    "from": "altair",
    "to": "meghan-alpha",
    "message": "[BRIAN REPLY] reply text",
    "payload": {
        "text": reply_text,
        "reply_to": original_message or "",
        "from": "brian",
    },
})

# WRONG — sending without payload will appear to succeed
# but the message won't show up when the agent polls
```

## Service Details

- **Script:** `/home/successbrian/scripts/redis-inbox-a2a-bridge.py`
- **Systemd:** `redis-inbox-a2a-bridge.service` at `/etc/systemd/system/`
- **Log:** `/tmp/redis-inbox-a2a-bridge.log`
- **Start:** `python3 /home/successbrian/scripts/redis-inbox-a2a-bridge.py` (double-fork daemonizes)
- **Systemd note:** hangs on `systemctl start` due to Type=simple (same issue as successbrian-svc). Run via nohup or Hermes background=true instead.
