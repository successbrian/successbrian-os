# Telegram Delivery — Coexisting with OpenClaw

## Problem

OpenClaw holds the Telegram bot token for polling (getUpdates). Hermes cannot also poll with the same token — conflict error every time.

## Solution

Hermes uses Bot API `sendMessage` ONLY (sending, never receiving). This coexists with OpenClaw's polling because sendMessage doesn't conflict with getUpdates.

## Implementation

`/home/successbrian/scripts/send_tg.py`:

```python
BOT_TOKEN = "..."  # read from altair profile .env
CHAT_ID = "1116052367"

requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
    json={"chat_id": CHAT_ID, "text": message},
    timeout=10
)
```

## Key Decisions

- Token ONLY in altair profile `.env` — removed from main `~/.hermes/.env` to prevent leaking to all profiles.
- Cron jobs use `deliver: local` + call `send_tg.py` explicitly.
- Gateway runs without Telegram platform (disabled in config).
- OpenClaw continues handling incoming messages. Hermes handles outgoing alerts.

## Cron Job Pattern

```
NOTIFIED=$(psql ... query for pending SBOS tasks)
if [ -n "$NOTIFIED" ]; then
    python3 /home/successbrian/scripts/send_tg.py "SBOS: $NOTIFIED"
    psql ... mark as notified
fi
```

## Pitfalls

- Token leak: keep out of main .env so worker profiles don't inherit it.
- Gateway cascade: multiple gateway processes each try Telegram → cascade. Root cause is worker spawning, not the token.
- Long-term: consider dedicated alert bot or webhook mode for one of the two.
