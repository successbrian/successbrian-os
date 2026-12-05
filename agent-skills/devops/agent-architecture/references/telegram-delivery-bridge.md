# Telegram Delivery Bridge — Coexisting with OpenClaw

**Built:** August 10, 2026. Altair session.

## Problem

Hermes gateway cannot connect to Telegram when OpenClaw is running — both use the same bot token, and Telegram only allows ONE polling connection per token. The gateway's built-in Telegram adapter uses polling (getUpdates), causing permanent conflicts.

## Solution: Send-Only Bridge

Use the Telegram Bot API directly for OUTBOUND messages only. No polling, no conflict.

### Script: `/home/successbrian/scripts/send_tg.py`

```python
import requests, sys

# Read token from altair profile (NOT main .env — prevents leaks)
BOT_TOKEN = None
with open("/home/successbrian/.hermes/profiles/altair/.env") as f:
    for line in f:
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            BOT_TOKEN = line.split("=", 1)[1].strip()

CHAT_ID = sys.argv[2] if len(sys.argv) > 2 else "1116052367"

r = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
    json={"chat_id": CHAT_ID, "text": sys.argv[1]},
    timeout=10
)
```

### Key Design Decisions

1. **Token lives ONLY in profile .env** — Main `.env` must NOT have Telegram token (prevents all profiles from inheriting it)
2. **sendMessage only** — Never calls getUpdates. Zero conflict with OpenClaw.
3. **Cron jobs use `deliver: local`** — They don't try Hermes's built-in Telegram. Instead they call `python3 ~/scripts/send_tg.py "message"`
4. **Gateway Telegram disabled** — `gateway.platforms.telegram.enabled: false` in config.yaml

### Cron Job Pattern

```
deliver: local
prompt: |
  NOTIFIED=$(psql ... query for tasks ...)
  if [ -n "$NOTIFIED" ]; then
    python3 /home/successbrian/scripts/send_tg.py "Alert: $NOTIFIED"
    psql ... mark as notified ...
  fi
```

### Pitfalls

- If token leaks to main `.env`, ALL profiles inherit it and fight for connection
- Gateway cascade (--replace spawn loop) creates 40+ processes that all try Telegram
- The gateway must be killed completely (pkill -9) and restarted clean after removing token from main .env
- 60s+ wait needed for Telegram to release polling lock between restarts
