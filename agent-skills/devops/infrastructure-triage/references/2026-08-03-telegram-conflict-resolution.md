# Telegram Polling Conflict Resolution — Aug 3, 2026

## Root Cause

22 stale gateway processes (from Jul 31) were all polling the same Telegram bot token simultaneously. Telegram's `getUpdates` API enforces one active long-poll per bot token — so 22 processes were fighting, and Telegram kept terminating older long-polls with 409 Conflict. This cascaded into the Hermes gateway's asyncio crash, killing the internal cron scheduler, triggering Mavity freeze detection, and restarting the gateway — then the cycle repeated.

The root cause was `telegram-router.service` with `Restart=always` and `RestartSec=5`, which caused `telegram_router.py` to respawn every 5 seconds after being killed. Each respawn held a long-poll on the Telegram bot token, creating new 409 conflicts.

## Redundant Services (All Disabled + Masked)

| Service | Process | Status |
|---------|---------|--------|
| `altair-direct-telegram.service` | `altair_direct_telegram.py` | **Disabled + masked** |
| `telegram-router.service` | `telegram_router.py` | **Disabled + masked** |
| `altair-telegram.service` | `@altairaltair_bot` pipe | **Disabled + masked** (was still a real file, needed manual symlink) |

## Fix Procedure

```bash
# 1. Kill ALL stale gateway processes (22 found in this session)
ps aux | grep -E "telegram|Telegram" | grep -v grep
# Kill all stale instances:
sudo systemctl stop altair-direct-telegram.service telegram-router.service altair-telegram.service
sudo systemctl disable altair-direct-telegram.service telegram-router.service altair-telegram.service
sudo systemctl mask altair-direct-telegram.service telegram-router.service altair-telegram.service
pkill -f altair_direct_telegram.py; pkill -f telegram_router.py
# Also kill any stale Hermes gateway processes from prior sessions:
pkill -f "hermes.*gateway"  # CAREFUL: only if multiple old instances exist

# 2. Remove dispatcher lock left by killed processes
rm -f ~/.hermes/kanban/.dispatcher.lock

# 3. Wait for Telegram's server-side session cache to expire (10-30 min)
# IMPORTANT: getUpdates and deleteWebhook do NOT clear cached long-poll sessions.
# Telegram holds these server-side until its internal timeout fires.
# Do NOT waste time calling getUpdates or deleteWebhook to "clear" sessions.

# 4. Upgrade Hermes agent to latest upstream (v0.20.0+) for proper conflict handling
cd ~/.hermes/hermes-agent && git pull origin main
# v0.20.0 includes proper retry logic with exponential backoff in telegram adapter

# 5. Restart the Hermes gateway ONCE to establish a clean Telegram session
sudo systemctl restart hermes-gateway-altair.service

# 6. Verify only one Telegram poller remains
ps aux | grep -E "telegram" | grep -v grep
```

## Why getUpdates and deleteWebhook Don't Fix 409s

- `getUpdates` with `offset=0&timeout=1` succeeds and clears the pending update queue, but does NOT expire Telegram's cached long-poll sessions on the server side.
- `getUpdates` with `timeout=0` (no long-poll) also clears the pending queue without creating a new long-poll session — useful as a diagnostic step.
- `deleteWebhook` returns "Webhook is already deleted" when no webhook is configured, and does NOT expire long-poll sessions either.
- `setWebhook` with empty URL confirms no webhook is set; `getWebhookInfo` shows `pending_update_count: 0` — useful for ruling out webhook interference.
- Telegram's server-side session cache persists until its internal timeout fires (potentially 10-30+ minutes after the last process holding a session was killed).

## Diagnostic Tools (Verified)

| Tool | Command | Result | Use |
|------|---------|--------|-----|
| `getUpdates` (flush) | `curl -s "https://api.telegram.org/bot<TOKEN>/getUpdates" --data-urlencode "offset=0" --data-urlencode "timeout=1"` | `{"ok":true,"result":[]}` | Clears pending queue, no long-poll created |
| `getUpdates` (no long-poll) | `curl -s "https://api.telegram.org/bot<TOKEN>/getUpdates" --data-urlencode "offset=0" --data-urlencode "timeout=0"` | `{"ok":true,"result":[]}` | Immediate response, no long-poll created |
| `getWebhookInfo` | `curl -s "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"` | `{"pending_update_count":0}` | Confirms no webhook interference |
| `setWebhook` (empty) | `curl -s "https://api.telegram.org/bot<TOKEN>/setWebhook" --data-urlencode "url="` | "Webhook is already deleted" | Confirms webhook is deleted |
| `HERMES_TELEGRAM_DISABLE_FALLBACK_IPS=1` | Env var before gateway start | No effect on 409 | Dead end — does not resolve session cache conflicts |

## ⚠️ Critical New Finding: Manual getUpdates Checks Can Cause 409

When checking if Telegram is ready after killing stale processes, use `getUpdates` with `timeout=0` (no long-poll) ONLY. Using `timeout=1` or any long-poll timeout creates a NEW long-poll session on Telegram's server. When the gateway then tries to start its own long-poll, Telegram rejects it with 409 because the check's session is still active.

This is counterintuitive — the check meant to verify readiness actually makes things worse. In the Aug 3 session, a manual `getUpdates` with `timeout=1` succeeded (HTTP 200), but the gateway immediately got 409 on startup because the check's long-poll session was still active on Telegram's server.

**Safe pre-start check:**
```bash
# Safe — no long-poll session created
curl -s "https://api.telegram.org/bot<TOKEN>/getUpdates" --data-urlencode "offset=0" --data-urlencode "timeout=0"
```

**Unsafe — creates a long-poll session that blocks the gateway:**
```bash
# UNSAFE — creates a long-poll session that persists on Telegram's server
curl -s "https://api.telegram.org/bot<TOKEN>/getUpdates" --data-urlencode "offset=0" --data-urlencode "timeout=1"
```

## Adapter Conflict Handling (Hermes v0.20.0)

The Hermes v0.20.0 Telegram adapter has two paths for handling 409 conflicts:

1. **Initial connect path** (`_start_polling_once`): Fails immediately on 409 — no retry logic at the adapter level.
2. **Retry path** (`_handle_polling_conflict`): 5 retries with exponential backoff (15s→25s→35s→45s→55s).

After 5/5 retries fail, the gateway enters the reconnection watcher (`_platform_reconnect_watcher`) which retries at 30s→60s→120s→240s→300s cap. Each retry hits 409 again because Telegram's server-side cached long-poll sessions persist.

**Critical:** The `_handle_polling_conflict` retry counter resets on each gateway restart. Even if the adapter had partially worked through its 5 retries, a gateway restart (by Mavity or systemd) resets the counter to 0. This means the gateway can never complete its conflict resolution cycle if it keeps restarting. The only fix is to stop restarting the gateway and wait for Telegram's session cache to expire.

**The `RestartSteps=5` limit in the service file** means systemd will attempt at most 5 restarts within a 300-second (5-minute) window. After 5 failed restarts, systemd stops trying and the gateway stays down. This prevents the gateway from endlessly creating new long-poll sessions, but it also means the gateway won't recover on its own even after Telegram's session cache expires, because the 5 restart attempts may have already been consumed by earlier failures. After resolving the root cause, manually restart the gateway with `sudo systemctl restart hermes-gateway-altair.service`.

## Stale Processes Persist After Kill

A critical finding from the Aug 3 session: after killing stale gateway processes, 9 additional stale gateway processes (`hermes_cli.main gateway run --replace`) were still running from a prior session (started at 21:40). These were not caught by the initial `pkill -f altair_direct_telegram.py; pkill -f telegram_router.py` commands because they were Hermes gateway processes, not the specific duplicate poller scripts.

**Fix:** Use `pkill -f "hermes.*gateway"` to catch all stale gateway processes, not just the specific duplicate poller scripts.

```bash
# Kill ALL stale gateway processes (not just specific scripts)
pkill -f "hermes.*gateway"

# Verify none remain
ps aux | grep "hermes_cli.main gateway" | grep -v grep
```

## Token Extraction Failure on getUpdates

When calling `getUpdates` with a very high offset (e.g., `offset=999999999`), the Telegram API returns HTTP 401 Unauthorized if the bot token extraction from `.env` fails. This happened during the Aug 3 session when the token was redacted as `***` in the .env file, causing the curl command to construct an invalid API URL.

**Fix:** Always extract the token correctly from `.env`:
```bash
TOKEN=$(grep "TELEGRAM_BOT_TOKEN" ~/.hermes/profiles/altair/.env | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
```

## Scheduled Restart Workflow (Aug 3 Follow-Up)

When Telegram sessions won't expire quickly enough for an immediate restart, use a scheduled restart approach:

1. Stop the gateway: `sudo systemctl stop hermes-gateway-altair.service`
2. Kill all stale processes: `pkill -f "hermes.*gateway"`
3. Remove dispatcher lock: `rm -f ~/.hermes/kanban/.dispatcher.lock`
4. Set up a cron job to restart at a scheduled time (e.g., 6am):
   ```bash
   echo "0 6 4 8 * /tmp/telegram_restart.sh >> /tmp/telegram_restart.log 2>&1" | crontab -
   ```
5. Optionally set up a monitoring cron to check readiness earlier (every 30 min):
   ```bash
   echo "*/30 5-23 4 8 * /tmp/telegram_monitor.sh" | crontab -
   ```
6. The restart script should verify Telegram is ready using `getUpdates` with `timeout=0` (NOT `timeout=1`) before starting the gateway.

**Key insight:** The restart script must use `getUpdates` with `timeout=0` for the readiness check. Using `timeout=1` creates a new long-poll session that blocks the gateway on startup.

## DeepSeek API Key HTTP 401 (Invalid Key)

**Symptom:** All DeepSeek API calls return `{"error":{"message":"Authentication Fails, Your api key: ****7MH4 is invalid","type":"authentication_error"}}` with HTTP 401.

**Root cause:** The `DEEPSEEK_API_KEY` in `~/.hermes/profiles/altair/.env` has been invalidated or expired. This is distinct from HTTP 402 (Insufficient Balance) — 401 means the key itself is rejected by the API.

**Fix:** Brian must regenerate the DeepSeek API key from the DeepSeek dashboard and update `DEEPSEEK_API_KEY` in all `.env` files. The kilocode fallback provider should continue working during the transition.

**Pitfall:** Do not confuse HTTP 401 (invalid key) with HTTP 402 (insufficient balance). 401 means the key is rejected entirely; 402 means the key works but the account has billing issues. The fix is different for each.

## Post-Fix Notes

- Telegram conflicts may persist briefly after fix due to server-side caching of stale long-poll sessions. Hermes gateway's built-in conflict handling retries with exponential backoff (15s→25s→35s→45s→55s, then reconnection watcher at 30s→60s→120s→240s→300s).
- The 22 stale processes caused conflicts every ~25-30 seconds. After killing them and upgrading to v0.20.0, the gateway's built-in adapter handles remaining conflicts properly.
- `cron_ticker.py` runs as standalone process independent of the gateway, providing resilience.
- Mavity watchdog correctly detects freezes and restarts the gateway.
- If conflicts persist after 30 minutes, investigate whether a process is still holding a long-poll (check `ps aux | grep telegram`).
- After masking `telegram-router.service`, only 1 altair gateway process remained (no cascade).
- The `altair-telegram.service` was still a real file (not masked) — needed manual `ln -sf /dev/null` symlink.
- The dispatcher lock at `~/.hermes/kanban/.dispatcher.lock` was held by a stale gateway process (PID 10736) and needed removal.
- Manual `getUpdates` checks with `timeout>0` create new long-poll sessions that cause 409 on the next gateway start — always use `timeout=0` for pre-start checks.
- 9 additional stale gateway processes were found running after initial kill attempts — use `pkill -f "hermes.*gateway"` to catch all of them.
- **Scheduled restart approach:** When Telegram sessions won't expire quickly enough, set up a cron job to restart the gateway at a scheduled time (e.g., 6am) after checking Telegram readiness with `getUpdates` using `timeout=0`. A monitoring cron job (every 30 min) can alert if sessions expire earlier. This avoids the cycle of immediate restarts that recreate 409 conflicts.
- **DeepSeek API key returned HTTP 401 (invalid key) during this session** — the `DEEPSEEK_API_KEY` in `.env` was rejected by the API. This is distinct from HTTP 402 (insufficient balance). The kilocode fallback continued working during this outage.