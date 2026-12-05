# DeepSeek State Volatility — Sep 16 2026 Observation

## What happened

DeepSeek transitioned from "verified available" to "DEPROVISIONED" within ~4.5 hours on Sep 16:

| Time (CDT) | State | Source |
|------------|-------|--------|
| Sep 16 03:05 | $48.70 available, is_available=true | api.deepseek.com/user/balance |
| Sep 16 07:30 | DEPROVISIONED, KEY_NOT_FOUND | check-deepseek-balance.sh |

Both `altair/.env` and `real-estate-lead/.env` confirmed no `DEEPSEEK_API_KEY` at 07:30.

## Why it matters for the verification gate

The DeepSeek broadcast (outbox id=64807, issued Sep 15 18:47 CDT) is now >12h old — **outside the 6h cooldown window**. This means:

- The root-cause dedup protection the broadcast provided for DeepSeek-dependent metrics (vera, email, oliabo_leads) has **lapsed**.
- Future sessions that see DeepSeek DEPROVISIONED with expired cooldowns on individual metrics must assess each metric independently (cooldown check → hard-stop check → fix availability check) rather than relying on the broadcast as dedup cover.
- The current state is: all DeepSeek-dependent metrics have no executable fixes (check_email_pipeline and restart_vera_worker are dead ends), so [SILENT] is still correct — but for individual-gate reasons, not broadcast-dedup reasons.

## Key lesson

DeepSeek state can flip from "available" to "DEPROVISIONED" within hours. Never rely on earlier balance/availability reports — verify live state at decision time via `check-deepseek-balance.sh` AND `grep -q DEEPSEEK_API_KEY` on the active profile's `.env`.
