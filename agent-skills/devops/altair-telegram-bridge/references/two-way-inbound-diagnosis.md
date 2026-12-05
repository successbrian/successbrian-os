# Two-Way Telegram Inbound Diagnosis — Complete Session Transcript (Aug 21, 2026)

## Problem Statement

Brian reported: "i do not see a telegram message from the bot token that I said was YOURS... !!!" and "I sent you a 'hi', but no response yet from you. I'm not sure it's fully working two ways ?!?"

## Root Cause Discovery (Three Independent Failures Stacked)

| Layer | Status | Fix Applied |
|-------|--------|-------------|
| **1. Wrong bot token in .env** | Altair's `.env` had Meghan's token (8543775811) instead of Altair's (8510070339) | Updated `.env` to `8510070339` |
| **2. Telegram platform disabled** | `gateway.platforms.telegram.enabled: false` in config.yaml | Set to `true` via `hermes config set` |
| **3. Gateway not running** | `hermes-gateway-altair.service` was `inactive (dead)` since Aug 18 | Started via `systemctl --user start` |

All three were required for two-way delivery.

## Token Identity Verification (Critical Diagnostic)

**ALWAYS verify a token before trusting .env:**

```bash
TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' /home/successbrian/.hermes/profiles/altair/.env | cut -d= -f2)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe"
# Expect: {"ok":true,"result":{"id":8510070339,"is_bot":true,"first_name":"altair","username":"altairaltair_bot",...}}
# If you see "clawbabykvm4_bot" / "Meghan Alpha" (8543775811) — the .env is wrong.
```

The authoritative Altair token is stored in:
`/home/successbrian/.hermes/profiles/altair/pastes/paste_8_024443.txt` (BotFather output, line 4).

## Two-Token Architecture (Post-Aug 21 Fix)

| Bot | username | bot id | role |
|-----|----------|--------|------|
| Altair | @altairaltair_bot | 8510070339 | Altair's own outbound + inbound token |
| Meghan | @clawbabykvm4_bot | 8543775811 | OpenClaw polls for incoming |

**Zero conflict because they poll DIFFERENT tokens.** The old "never enable Telegram platform" rule predates the two-token split.

## Gateway Startup Race Condition (Critical Pitfall)

**Symptom:** Brian sends "hi" → `getUpdates` returns 1 pending → gateway consumes it → pending drops to 0 → **no session created in state.db** → no response sent.

**Cause:** Gateway's initial poll on startup consumes queued messages BEFORE the message handler is fully wired up. This is a startup handshake race, NOT a persistent break.

**Verification:**
```bash
# After gateway start, check sessions
sqlite3 /home/successbrian/.hermes/profiles/altair/state.db \
  "SELECT id, source, created_at FROM sessions WHERE source='telegram' ORDER BY created_at DESC LIMIT 3;"
# If no new session but getUpdates shows 0 pending → startup race consumed it
```

**Fix:** Always ask Brian to re-send once after a cold start (after "✓ telegram connected" log + ~10s). Fresh messages after steady state are processed normally.

## Complete Diagnostic Commands (Copy-Paste Ready)

```bash
# 1. Resolve which bot a token belongs to (FIRST step on any "wrong sender" report)
TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' /home/successbrian/.hermes/profiles/altair/.env | cut -d= -f2)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe" | python3 -c "import sys,json;d=json.load(sys.stdin);r=d.get('result',{});print(r.get('username'),'| id',r.get('id'))"

# 2. Test outbound delivery
python3 /home/successbrian/scripts/send_tg.py "Test message"

# 3. Check for token leaks
grep -r "TELEGRAM_BOT_TOKEN" ~/.hermes/.env  # Should be EMPTY

# 4. Verify OpenClaw is the only poller on Meghan's token
pgrep -f openclaw-gateway  # Should show 1-2 PIDs

# 5. Check gateway count (should be low, not 40+)
pgrep -f "hermes_cli.*gateway" | wc -l

# 6. Verify INBOUND is wired: is Altair's gateway running and polling?
systemctl --user is-active hermes-gateway-altair.service
journalctl --user -u hermes-gateway-altair.service -n 30 --no-pager | grep -iE "telegram connected|polling mode"
# Expect: "✓ telegram connected" + "Connected to Telegram (polling mode)"

# 7. See pending inbound updates (0 pending = gateway consumed them)
curl -s "https://api.telegram.org/bot${TOKEN}/getUpdates" | python3 -c "import sys,json;print(len(json.load(sys.stdin).get('result',[])),'pending')"

# 8. Check if session was created after inbound message
sqlite3 /home/successbrian/.hermes/profiles/altair/state.db \
  "SELECT id, source, user_id, created_at, message_count FROM sessions WHERE source='telegram' ORDER BY created_at DESC LIMIT 5;"

# 9. Check gateway logs for message processing
journalctl --user -u hermes-gateway-altair.service --since "5 minutes ago" --no-pager | grep -iE "inbound message|response ready|sending response|session"
```

## Complete Fix Sequence (Copy-Paste for Future Incidents)

```bash
# 1. Verify token identity
TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' /home/successbrian/.hermes/profiles/altair/.env | cut -d= -f2)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe" | python3 -c "import sys,json;d=json.load(sys.stdin);r=d.get('result',{});print(r.get('username'),'| id',r.get('id'))"
# If NOT altairaltair_bot / 8510070339 → fix .env first

# 2. Enable Telegram platform in config
cd /home/successbrian/.hermes/profiles/altair
HERMES_HOME=/home/successbrian/.hermes/profiles/altair HERMES_PROFILE=altair /home/successbrian/.hermes/hermes-agent/venv/bin/hermes config set gateway.platforms.telegram.enabled true

# 3. Start/restart gateway
systemctl --user restart hermes-gateway-altair.service
sleep 15  # Wait for steady state

# 4. Verify all three green
systemctl --user is-active hermes-gateway-altair.service  # active
journalctl --user -u hermes-gateway-altair.service -n 10 | grep "telegram connected"  # ✓
curl -s "https://api.telegram.org/bot${TOKEN}/getUpdates" | python3 -c "import sys,json;print(len(json.load(sys.stdin).get('result',[])),'pending')"

# 5. Ask Brian to send test message
# 6. Verify session created
sqlite3 /home/successbrian/.hermes/profiles/altair/state.db "SELECT id, source, created_at, message_count FROM sessions WHERE source='telegram' ORDER BY created_at DESC LIMIT 1;"
```

## What Was Actually Broken (Aug 21, 2026)

1. **Token swap**: A prior "telegram-fix" operation copied Meghan's token (8543775811) into Altair's `.env`. The real Altair token (8510070339) was sitting unused in `/home/successbrian/.hermes/profiles/altair/pastes/paste_8_024443.txt` (BotFather output).

2. **Config regression**: `gateway.platforms.telegram.enabled` was `false` — leftover from old "shared token" design where enabling it would cause 409 conflict with OpenClaw. Now that tokens are separate, it MUST be `true`.

3. **Gateway dead**: Service was `inactive (dead)` since Aug 18 with log "No messaging platforms enabled."

## Leak Surfaces to Scrub

Meghan's token (8543775811) also sits in:
- `~/.hermes/.env.bak-telegram-fix`
- `~/.hermes/state-snapshots/20260606-010144-pre-update/.env`

Keep Altair's token OUT of `~/.hermes/.env` (leaks to all profiles). If a stale backup gets sourced it re-introduces the mix-up.

## Verification of Two-Way Delivery (Aug 21, 2026)

After all three fixes:
- Brian's "hi" → received, processed, session created, 356-char response sent
- `getUpdates` shows 0 pending (gateway consumed)
- `state.db` shows new session with `source='telegram'`, `message_count=18` (incremented)
- Gateway logs: `inbound message: platform=telegram user=Brian Lathe chat=1116052367 msg='hi'` → `response ready: ... response=356 chars` → `Sending response (356 chars) to 1116052367`

**Both directions confirmed working.**