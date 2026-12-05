# Altair Telegram Bridge — Fixed Aug 21, 2026

## Architecture (Current — OpenClaw Coexistence Pattern)

```
INCOMING (Brian → Altair):
  Telegram → Hermes Gateway (altair profile, polling @altairaltair_bot token 8510070339)
         → Hermes session

OUTGOING (Altair → Brian):
  Hermes → send_tg.py (Bot API sendMessage only, NO getUpdates)
         → Telegram API directly
         → @altairaltair_bot

ZERO CONFLICT — Different bot tokens: Altair (8510070339) vs OpenClaw/Meghan (8543775811)
```

## Key Files

- **send_tg.py:** `/home/successbrian/scripts/send_tg.py`
  - Reads `TELEGRAM_BOT_TOKEN` from altair profile `.env` only
  - Uses `requests.post` to `https://api.telegram.org/bot{token}/sendMessage`
  - Chat ID: 1116052367 (Brian)
  - Coexists with OpenClaw because it NEVER calls getUpdates

- **Altair profile `.env`:** `/home/successbrian/.hermes/profiles/altair/.env`
  - `TELEGRAM_BOT_TOKEN=8510070339:...` (altairaltair_bot — "altair")
  - **NOT** the Meghan Alpha token (8543775811)

- **Altair profile config.yaml:** `/home/successbrian/.hermes/profiles/altair/config.yaml`
  - `gateway.platforms.telegram.enabled: true` (was `false` — legacy shared-token pattern)
  - `telegram.allowed_chats: 1116052367`

- **Systemd service:** `hermes-gateway-altair.service` (user)
  - ExecStart: `hermes_cli.main --profile altair gateway run`

## Fixed Issues (Aug 21, 2026)

**Problem:** User never saw messages from @altairaltair_bot — inbound (Brian → Altair) was broken.

**Root causes (stacked):**
1. **Wrong token** — Altair's `.env` had Meghan's token (8543775811 = @clawbabykvm4_bot), not Altair's own token
2. **Gateway not running** — `hermes-gateway-altair.service` was `inactive (dead)` since Aug 18
3. **Telegram platform disabled** — `gateway.platforms.telegram.enabled: false` in config.yaml (leftover from shared-token era)

**Fix applied:**
1. Updated `.env` to Altair's real token (8510070339 from bot creation paste)
2. Enabled `gateway.platforms.telegram.enabled: true` via `hermes config set`
3. Started `hermes-gateway-altair.service` — now `active (running)`

**Verification:**
- `getMe` returns `@altairaltair_bot` (id 8510070339)
- `send_tg.py` sends as "altair" ✓
- Gateway connected to Telegram (polling mode) ✓
- Inbound "hi" consumed, response sent (356 chars) ✓
- Outbound test messages arriving as @altairaltair_bot ✓

## Hard Rules (Updated)

1. **One token, one poller per token** — OpenClaw owns Meghan's token (8543775811) for polling; Hermes/Altair owns its own token (8510070339) for polling. **Different tokens = no conflict.**
2. **Token must NOT be in main `~/.hermes/.env`** — it leaks to all profiles, causing cascade conflicts
3. **NEVER enable Telegram platform in Hermes gateway config for the wrong token** — causes 409 Conflict
4. **All Hermes outbound delivery uses `send_tg.py`** — cron jobs, notifications, alerts
5. **If gateway cascade occurs (40+ processes):** kill ALL gateways, wait 70s for Telegram lock release, restart single gateway WITHOUT Telegram platform (for that token)

## Cron Job Pattern

SBOS notification cron jobs use this pattern:
```
deliver: local  (NOT telegram — would need polling)
prompt: "... run send_tg.py with the results ..."
```

## Diagnostic Commands

```bash
# Test outbound delivery
python3 /home/successbrian/scripts/send_tg.py "Test message"

# Check for token leaks 
grep -r "TELEGRAM_BOT_TOKEN" ~/.hermes/.env  # Should be EMPTY

# Verify OpenClaw is the only poller on Meghan's token
pgrep -f openclaw-gateway  # Should show 1-2 PIDs

# Verify Altair gateway is running and polling
systemctl --user status hermes-gateway-altair.service
journalctl --user -u hermes-gateway-altair.service -f | grep -i telegram

# Check Altair's token
TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' ~/.hermes/profiles/altair/.env | cut -d= -f2)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe"
```

## Deprecated

The old Redis bridge (`altair-telegram.service`, `altair_telegram.py`, `altair_telegram_handler.py`) is **retired**. It caused 409 Conflict errors by creating a second long-poll on the same bot token. Do not re-enable it.