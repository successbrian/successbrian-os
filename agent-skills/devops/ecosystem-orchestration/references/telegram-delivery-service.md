# Telegram Delivery Service (successbrian-svc)

## Overview
`successbrian-svc` is the Redis → Telegram delivery bridge. It reads from Redis `successbrian:outbox`, sends messages to Telegram, and routes replies back to agents.

## Location
- Script: `/home/successbrian/.local/bin/successbrian-svc`
- Systemd: `/etc/systemd/system/successbrian-svc.service` (inactive by default)
- Logs: `/tmp/successbrian-svc.log`

## Router Identity (Discovered Jul 28)

`successbrian-svc` IS the Router Agent from the blueprint. Hybrid architecture: reads Redis (OpenClaw pattern), delivers to Telegram (Hermes pattern), custom Python for reply routing. Three functions confirmed in code: outbound delivery, `poll_telegram()` via getUpdates, `route_reply()` via `successbrian:inbox:<agent>`.

## Meghan's Telegram Gap

Brian reports messaging Meghan's Telegram and getting no response. Investigation findings:
- successbrian-svc uses Brian's bot token (TELEGRAM_BOT_TOKEN from .env)
- Meghan may have a separate bot token — not found in configs
- Meghan's daemon (`meghan_alpha.py`) reads from PostgreSQL `intel_buffer`, NOT Telegram
- Reply routing code exists and works for Brian's bot — the gap is Meghan's separate channel

## Outbound Health (Jul 28)

Logs confirm active delivery: "Delivered meghan" messages every ~2 minutes. Occasional send failures ("Failed delivery from dealsdesk" at 02:18).
```bash
systemctl status successbrian-svc.service
# Look for: Active: active (running)
# If inactive (dead): messages queue in Redis but never reach Telegram
```

## Common Failure Mode
**Service is `inactive (dead)`**
- Messages queue in Redis `successbrian:outbox`
- Agents appear "not responding" on Telegram
- A2A hub shows agents as active, but no Telegram replies

## Fix
```bash
# Option 1: Run directly
nohup /home/successbrian/.local/bin/successbrian-svc > /tmp/successbrian-svc.log 2>&1 &

# Option 2: Check if systemd service needs activation
# Service is enabled but may need manual start
```

## Verification
Check log output:
```
[2026-07-17 17:31:22,753] [successbrian] Telegram: yes
[2026-07-17 17:31:23,500] [successbrian] Sent msg_id=95783
[2026-07-17 17:31:23,570] [successbrian] Delivered meghan (msg_id=95783)
```

## Agent Routing
The service routes replies via `@agentname` format or reply-to-message lookup.
- Reply with `@meghan-alpha` or `@mavity-zero` to route to specific agent
- Reply to a message with `[agent:agent-name]` for fallback routing