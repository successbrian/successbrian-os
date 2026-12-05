# Telegram Bot Token Extraction Pattern

When a standalone Python agent (not running through the Hermes gateway) needs to send Telegram messages, it needs the bot token from the Hermes `.env` file.

## Token Location

```
~/.hermes/.env
Line: TELEGRAM_BOT_TOKEN=854377...7MH4
```

## Extraction Pattern

```python
TELEGRAM_BOT_TOKEN ***
env_paths = [
    os.path.expanduser("~/.hermes/.env"),
    "/home/successbrian/.hermes/.env",
]
for ep in env_paths:
    if os.path.exists(ep):
        with open(ep) as f:
            for line in f:
                if line.startswith("TELEGRAM_BOT_TOKEN=***":
                    TELEGRAM_BOT_TOKEN *** 1)[1].strip().strip("'\"")
                    break
        if TELEGRAM_BOT_TOKEN:
            break
```

## Sending a Message

```python
def send_telegram(message, token, chat_id="1116052367"):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }).encode()
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        resp = json.loads(r.read())
        return resp.get("ok")
```

## Chat ID

Brian's DM: `1116052367`

The DealsDesk profile gateway config confirms: `allowed_chats: 1116052367` in `~/.hermes/profiles/dealsdesk/config.yaml`.
