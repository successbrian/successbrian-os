---
name: altair-telegram-bridge
description: "@altairaltair_bot — Brian's dedicated Telegram chat with Altair via SBOS outbox"
version: 2.1.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Altair Telegram Bridge — OpenClaw Coexistence Pattern

## Architecture (Aug 21, 2026 — TWO-TOKEN UPDATE — CONFIRMED WORKING)

**TWO distinct bot tokens now exist. Never let them cross.**

| Bot | username | bot id | role |
|-----|----------|--------|------|
| Altair | @altairaltair_bot | 8510070339 | Altair's OWN outbound + inbound token |
| Meghan | @clawbabykvm4_bot | 8543775811 | OpenClaw polls for incoming |

**The Golden Rule: one poller per token.** OpenClaw polls the Meghan token (8543775811). Altair's OWN gateway polls Altair's token (8510070339). Because the tokens are now distinct, BOTH can poll simultaneously with zero 409 conflict — the conflict only happens when two processes poll the SAME token.

```
INCOMING (Brian → Altair):
  Telegram @altairaltair_bot → Altair's hermes-gateway-altair.service
                                (polls 8510070339, telegram platform ENABLED)
                                → Hermes session

INCOMING (Brian → Meghan):
  Telegram @clawbabykvm4_bot → OpenClaw (polls 8543775811)

OUTGOING (Altair → Brian):
  Hermes → send_tg.py (Bot API sendMessage only, NO getUpdates)
         → Telegram API directly (token 8510070339)
```

**Two-way delivery requires ALL THREE halves alive (all three were broken Aug 21):**
1. `TELEGRAM_BOT_TOKEN` in altair `.env` = 8510070339 (Altair's own, NOT Meghan's)
2. `gateway.platforms.telegram.enabled: true` in altair config.yaml
3. `hermes-gateway-altair.service` actually running (was `inactive (dead)` since Aug 18)

**Verification (Aug 21, 2026):** All three fixed. Inbound + outbound confirmed working end-to-end. Brian's "hi" received, processed, session created, 356-char response sent.

## Token Identity — verify before you trust .env

The #1 failure mode (hit Aug 21, 2026): Altair's profile `.env` had Meghan's token
(`8543775811`) instead of Altair's (`8510070339`), so every "Altair" message arrived
labeled "Meghan Alpha" and Brian saw nothing from the bot he assigned to Altair.
A prior "telegram-fix" operation copied Meghan's token into Altair's `.env`.

**ALWAYS resolve a token to its bot before assuming it's right:**

```bash
TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' /home/successbrian/.hermes/profiles/altair/.env | cut -d= -f2)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe"
# Expect: username "altairaltair_bot", id 8510070339
# If you see "clawbabykvm4_bot" / "Meghan Alpha" (8543775811) — the .env is wrong.
```

The authoritative Altair token (if you need to restore it) is stored in:
`/home/successbrian/.hermes/profiles/altair/pastes/paste_8_024443.txt` (BotFather output, line 4).

**Leak surfaces to scrub:** Meghan's token also sits in `~/.hermes/.env.bak-telegram-fix` and
`~/.hermes/state-snapshots/20260606-010144-pre-update/.env`. Keep Altair's token OUT of
`~/.hermes/.env` (rule 2 below); if a stale backup gets sourced it re-introduces the mix-up.

## Key Files

- **send_tg.py:** `/home/successbrian/scripts/send_tg.py`
  - Reads `TELEGRAM_BOT_TOKEN` from altair profile `.env` only
  - Uses `requests.post` to `https://api.telegram.org/bot{token}/sendMessage`
  - Chat ID: 1116052367 (Brian)
  - Coexists with OpenClaw because it NEVER calls getUpdates

## Hard Rules

1. **Altair's gateway MUST have `gateway.platforms.telegram.enabled: true`** to receive inbound on @altairaltair_bot. This does NOT conflict with OpenClaw because they poll DIFFERENT tokens (8510070339 vs 8543775811). The old "never enable Telegram platform" rule predates the two-token split.
2. **Token must NOT be in main ~/.hermes/.env** — it leaks to all profiles, causing cascade conflicts
3. **One process polls getUpdates per token** — OpenClaw polls 8543775811 (Meghan); Altair's gateway polls 8510070339 (Altair). No sharing.
4. **All Hermes outbound delivery uses send_tg.py** — cron jobs, notifications, alerts
5. **If gateway cascade occurs (40+ processes):** kill ALL gateways, wait 70s for Telegram lock release, restart single gateway per profile

## Cron Job Pattern

SBOS notification cron jobs use this pattern:
```
deliver: local  (NOT telegram — would need polling)
prompt: "... run send_tg.py with the results ..."
```

## Diagnostic Commands

```bash
# Resolve which bot a token belongs to (do this FIRST on any "wrong sender" report)
curl -s "https://api.telegram.org/bot${TOKEN}/getMe"   # expect altairaltair_bot / 8510070339

# Test outbound delivery
python3 /home/successbrian/scripts/send_tg.py "Test message"

# Check for token leaks  
grep -r "TELEGRAM_BOT_TOKEN" ~/.hermes/.env  # Should be EMPTY

# Verify OpenClaw is the only poller
pgrep -f openclaw-gateway  # Should show 1-2 PIDs

# Check gateway count (should be low, not 40+)
pgrep -f "hermes_cli.*gateway" | wc -l

# Verify INBOUND is wired: is Altair's gateway running and polling?
systemctl --user is-active hermes-gateway-altair.service   # expect: active
journalctl --user -u hermes-gateway-altair.service -n 30 --no-pager | grep -iE "telegram connected|polling mode"
#   expect: "✓ telegram connected" + "Connected to Telegram (polling mode)"

# See pending inbound updates (0 pending = the gateway consumed them)
curl -s "https://api.telegram.org/bot${TOKEN}/getUpdates" | python3 -c "import sys,json;print(len(json.load(sys.stdin).get('result',[])),'pending')"
```

## Pitfall: gateway startup race swallows the first inbound message

When the Altair gateway starts, its Telegram poller connects and immediately does an
initial `getUpdates`, which consumes any queued messages BEFORE the message handler is
fully wired up. Symptom: pending count drops 1→0 but no session spins up in
`state.db` (`SELECT id FROM sessions WHERE source='telegram'` stays stale). This is a
startup handshake race, not a persistent break — a FRESH message sent after the gateway
reaches steady state (the "✓ telegram connected" log line + ~10s) will be processed
normally. Always ask Brian to re-send once after a cold start rather than concluding
the bridge is broken.

## successbrian-svc — the ACTIVE cron delivery daemon (NOT retired)

Two separate Redis bridges exist — only ONE is retired:

| Bridge | Redis key | Status |
|--------|-----------|--------|
| `altair_telegram_handler.py` / `altair-telegram.service` | `altair:outbox` | **RETIRED** (409 conflict) |
| `successbrian-svc` (`/home/successbrian/.local/bin/successbrian-svc`) | `successbrian:outbox` | **ACTIVE** — the path cron jobs (incl. the :30 ecosystem analysis) + Meghan/DealsDesk use to reach Brian |

successbrian-svc: `blpop successbrian:outbox` → Telegram `sendMessage` (Markdown, chat 1116052367) → records in `ecosystem_central.public.successbrian_outbox` (columns `agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at`). Message JSON: `{"from":"<agent>","text":"...","priority":1|2|3,"urls":[]}` — `from` becomes the `[agent]` label; priority 1=🔴 issue, 2=🟡 update, 3=📋 question.

**Token source (Aug 22):** resolves from `~/.hermes/profiles/altair/auth.json` → `telegram.bot_token`, then falls back to `~/.hermes/.env` `TELEGRAM_BOT_TOKEN`. As of Aug 22 auth.json held **Meghan's** token (8543775811), so `[altair]` messages arrived labeled "Meghan Alpha". Always `getMe` the token before trusting it.

**Latency gotcha:** single-threaded loop blocks in `poll_telegram()` (`getUpdates` timeout=30), so an lpush'd message takes up to ~30s to deliver. Verify: `LLEN successbrian:outbox` == 0 AND the matching `successbrian_outbox` row has `telegram_message_id IS NOT NULL` (sent).

**Supervision (Aug 22):** daemon ran BARE — `successbrian-svc.service` unit was disabled-by-altair Aug 6; it runs as a detached `python3` process. No auto-restart if it dies. Check: `pgrep -af successbrian-svc`.

## Deprecated

The old Redis bridge (`altair-telegram.service`, `altair_telegram.py`, `altair_telegram_handler.py`) is **retired**. It caused 409 Conflict errors by creating a second long-poll on the same bot token. Do not re-enable it.

## References

- `references/handler-details.md` — retired Redis bridge internals (historical).
- `references/two-way-inbound-diagnosis.md` — full outbound + inbound diagnosis recipe, token cheat sheet, startup-race pitfall, and the exact `state.db` / `getUpdates` trace commands.