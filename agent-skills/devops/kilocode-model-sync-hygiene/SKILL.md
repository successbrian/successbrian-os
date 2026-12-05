---
name: kilocode-model-sync-hygiene
description: Use when auditing KiloCode sync scripts for auth/stale bugs.
version: 1.0.0
category: devops
tags: [kilocode, sync, maintenance, auth, staleness, cron, hygiene]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# kilocode-model-sync-hygiene

Operational maintenance and pitfall prevention for the KiloCode gateway model sync pipeline — the scripts, configs, and cron schedules that keep the shared model list fresh across the agent fleet.

Use this skill when:
- Setting up or troubleshooting the KiloCode model sync
- Auditing sync scripts for auth or config bugs
- Cleaning up stale model references after a model goes paid or offline
- Validating that the sync cron is actually scheduled and running

## Core Scripts (two copies exist — keep in sync)

| Path | Used by |
|------|---------|
| `/home/agents/workspace/scripts/kilocode-model-sync.py` | Hermes `kilocode_model_sync` tool |
| `/home/successbrian/.hermes/scripts/kilocode-model-sync.py` | Manual runs, older cron setups |

**Both copies must use the real API key** — see Pitfall: Auth Bug below.

## Standard Hygiene Checklist

Run `scripts/verify-kilocode-sync.py` to validate all of the following in one pass:

1. **Auth integrity** — neither sync script copy uses a hardcoded `***` Bearer token
2. **Stale model refs** — no profile `config.yaml` references a model that went paid or was removed from the API
3. **API key** — `KILOCODE_API_KEY` is non-empty in at least one profile `.env`
4. **Cron schedule** — the sync is scheduled on a recurring cron (see below)
5. **OpenClaw SQLite auth store** — if using OpenClaw with kilocode, verify `auth_profile_store` has the API key (see pitfall above)

## Pitfall: Hardcoded `***` Bearer Token in Sync Scripts (Aug 28-29, 2026)

**What happened:** Both copies of `kilocode-model-sync.py` had `f'Authorization: Bearer ***'` — a hardcoded placeholder. The `get_kilocode_key()` function was called and returned the real API key, but the curl command used `***` instead of `{api_key}`. Every sync silently failed with HTTP 401, and since the cron runs unattended, nobody noticed. The `kilocode-gateway.json` config retained stale data.

**Root cause:** The `***` is a redacted placeholder someone left in the code during development.

**Detection signals:**
- Sync script output shows `Total models from API: 0` or a JSON parse error (empty response from auth failure)
- `kilocode-gateway.json` `updated_at` is stale (hours/days old despite a cron schedule)
- Config file `free_models` count hasn't changed in days

**Fix:** Replace `Bearer ***` with `Bearer {api_key}` in the curl subprocess call. Verify the variable `api_key` is in scope (it's assigned on the line `api_key = get_kilocode_key()`):

```python
result = subprocess.run([
    'curl', '-s', '-H',
    f'Authorization: Bearer {api_key}',   # NOT ***
    KILOCODE_API,
], capture_output=True, text=True, timeout=30)
```

**Verify:** Run `python3 /home/agents/workspace/scripts/kilocode-model-sync.py` manually — if the API key is valid, you should see `Total models from API: 366` (or similar) followed by `Text LLMs - Free: N, Paid: M`.

**Prevention:** Add a check to `scripts/verify-kilocode-sync.py` (this skill's verification script) — it scans both script copies for `Bearer ***` on every run. Make this verification part of any setup that touches the sync script.

**Update (Aug 29, 2026):** The bug was independently rediscovered and fixed during a routine sync operation. Verification confirmed that after the fix:
- The sync script successfully fetches 366 total models from the API
- 22 free text LLMs are identified and stored in the shared config
- The `kilocode-gateway.json` file is updated with a current timestamp
- The `/model` command shows accurate model information

**Update (Aug 30, 2026):** During another routine verification, the same Authorization header bug was rediscovered in `/home/agents/workspace/scripts/kilocode-model-sync.py`. This indicates that either the previous fix did not persist across all environments or there was a regression. The fix was reapplied (changing `Authorization: Bearer ***` to `Authorization: Bearer {api_key}`) and verified successful. This reinforces the need for the automated checks in `scripts/verify-kilocode-sync.py` to catch such regressions early.

**Update (Sep 3, 2026) — Correction: `/models` endpoint is PUBLIC.** The KiloCode model catalog endpoint (`https://api.kilo.ai/api/gateway/models`) does NOT require authentication. This means the `Bearer ***` bug is **latent**, not a silent failure. On Sep 3, the sync successfully fetched 368 models (21 free, 15 paid) despite the `***` bearer token — there was no HTTP 401, no empty response, and no crash. The detection signals listed above (HTTP 401, "Total models from API: 0") are **incorrect for this endpoint** and would NOT trigger. The bug can only be caught via static code analysis (`verify-kilocode-sync.py` check `if "Bearer ***" in src`), making it critical that verification runs in CI/pre-commit, not just when symptoms appear. The recurring nature (Aug 28 → Aug 30 → Sep 3) confirms that runtime monitoring alone cannot catch this — static analysis is the only reliable detector.

**Update (Sep 3, 2026) — Script copy divergence.** The sync script exists in two locations. The fix was applied to `/home/agents/workspace/scripts/kilocode-model-sync.py` (the canonical copy used by the Hermes `kilocode_model_sync` tool), but `/home/successbrian/.hermes/scripts/kilocode-model-sync.py` (the older copy used by manual/cron setups) was NOT verified during this session and may still contain the `Bearer ***` bug. Run `python3 /home/successbrian/.hermes/profiles/altair/skills/devops/kilocode-model-sync-hygiene/scripts/verify-kilocode-sync.py` to confirm both copies are clean.

**Update (Sep 6, 2026) — Bug re-confirmed and fixed in canonical script.** During a scheduled cron sync run, the `Bearer ***` bug was **re-discovered** in `/home/agents/workspace/scripts/kilocode-model-sync.py` (line 91). The `api_key` variable was fetched correctly on line 84 but the curl command used a literal `***` instead of `{api_key}`. This is the third occurrence (Aug 28 → Aug 30 → Sep 3 → Sep 6), confirming that:
- Static analysis (`verify-kilocode-sync.py`) is the ONLY reliable detector — runtime monitoring missed it because the `/models` endpoint is public and returns data even with `***`
- The fix keeps regressing, likely due to script copy divergence or manual edits that don't propagate
- After fix: sync successfully fetched 371 total models, 22 free (17 true `:free` + 4 kilo-auto routers + 1 openrouter/free), 16 paid
- Previously-dropped models confirmed absent: `tencent/hy3:free`, `z-ai/glm-5.2:free`, `inclusionai/ling-3.0-tiny:free`, `inclusionai/ling-3.0-flash:free`, `poolside/laguna-m.1:free`, `kwaipilot/kat-coder-pro-v2.5:free`

**Note (Sep 3, 2026) — Pricing validation: `-1` means unlimited.** Auto-router models (`kilo-auto/frontier`, `kilo-auto/balanced`, `kilo-auto/efficient`) use `pricing.prompt = -1` (meaning "unlimited/included in plan"), NOT `0` (which means "actually free"). When validating that free models have zero cost, the correct check is `not (cost > 0)` — anything positive is charged. A naive `cost != 0` check would falsely flag `-1` models as paid and could cause them to be wrongly excluded from the free model list.

## Pitfall: OpenClaw SQLite Auth Store — API Key Not in SQLite (Aug 30, 2026)

Even when `models.json` has correct catalog entries and `openclaw.json` has `apiKey: "KILOCODE_API_KEY"`, OpenClaw sessions still fail with:
```
auth or provider access failed for kilocode
```

**Root cause**: OpenClaw reads API keys from the SQLite `auth_profile_store` table, NOT from JSON config files. The JSON `apiKey` field just names the env var to look up — the actual key must exist in the SQLite store. The gateway may have the env var but the SQLite store is empty.

**Detection**:
```bash
journalctl -u openclaw-gateway --since "5 minutes ago" --no-pager | grep "No API key found"
# → No API key found for provider "kilocode". Auth store: .../openclaw-agent.sqlite
```

**Fix**: Insert the key directly into SQLite:
```python
import sqlite3, json, time
kilo_key = open('/home/successbrian/.openclaw/.env').read().split('KILOCODE_API_KEY=')[1].split('\n')[0]
store_json = json.dumps({"apiKey": kilo_key, "providerId": "kilocode"})
conn = sqlite3.connect('/home/successbrian/.openclaw/agents/main/agent/openclaw-agent.sqlite')
conn.execute("INSERT OR REPLACE INTO auth_profile_store (store_key, store_json, updated_at) VALUES ('provider:kilocode', ?, ?)",
    (store_json, int(time.time())))
conn.commit()
conn.close()
```

**Danger**: The TUI's `/auth kilocode` command tries to fix this but runs as a subprocess without the `KILOCODE_API_KEY` env var. It fails and then **overwrites `models.json` with a stale/empty catalog**, breaking both the embedded TUI and the systemd gateway. Never run `/auth kilocode`. See `openclaw-infrastructure` skill for full procedure.

## Pitfall: Stale Model References in config.yaml fallback_providers (Aug 28, 2026)

**What happened:** `z-ai/glm-5.2:free` went paid on Aug 19, 2026, and was later **fully removed** from the KiloCode API (absent from both free and paid lists as of Aug 28). However, it remained in the `fallback_providers` list of 31 profile `config.yaml` files (all profiles using kilocode as a fallback). If the fallback chain ever reaches a stale model, it would 404 or 400, causing silent failures.

**Root cause:** When models go paid or are removed from the API, the model sync script updates `kilocode-gateway.json` but does NOT retroactively clean up `config.yaml` `fallback_providers` entries across profiles.

**Detection signals:**
- After a sync, compare `fallback_providers` model IDs against `free_models` + `paid_models` in `kilocode-gateway.json`
- `config.yaml` references a model ID with `:free` suffix that is no longer in `free_models`
- A model ID like `z-ai/glm-5.2:free` that appears in configs but is absent from the gateway config entirely

**Fix:**
1. After each sync, cross-check every profile's `config.yaml` fallback_providers against the current `free_models` list
2. Replace stale entries with a known-good free model (e.g. `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`)
3. Use a bulk script to update all profiles at once, with backups

See `references/stale-model-cleanup-session.md` for the full Aug 28 session details — 31 profiles fixed, backups saved to `/home/successbrian/.hermes/migrations/stale-model-bak/`.

**Prevention:** Run `scripts/verify-kilocode-sync.py` after every sync — it flags any config.yaml still referencing known-stale model IDs.

## Pitfall: Script Copy Divergence (Aug 28, 2026)

**What happened:** Two copies of the sync script exist at different paths. They diverged — the older copy at `/home/successbrian/.hermes/scripts/` had:
- The same `***` auth bug
- A profile path typo: `profiles/dealdsk/.env` (missing `s` in `dealdesk`)
- Stale model aliases (e.g. `kat-coder-free` → `kwaipilot/kat-coder-pro-v2.5:free` which went paid)

**Detection:** Diff the two files: `diff /home/agents/workspace/scripts/kilocode-model-sync.py /home/successbrian/.hermes/scripts/kilocode-model-sync.py`

**Fix:** Keep both copies in sync. When fixing a bug in one, fix it in both. Better: symlink the older copy to the canonical one, or migrate any cron referencing the old path to use the canonical script.

**Prevention:** Standardize on ONE script path. The Hermes `kilocode_model_sync` tool calls `/home/agents/workspace/scripts/kilocode-model-sync.py` — that is the canonical copy.

## Cron Scheduling Gap

**Observation (Aug 28, 2026):** The `kiicode-model-selector` skill documents a cron schedule of `0 */6 * * *`, but no cron job was found in `/etc/cron.d/` or in any profile's crontab referencing `kilocode-model-sync`. The sync only runs when manually triggered via the Hermes tool.

**Action:** If autonomous syncing is desired, set up a cron:
```bash
# Add to root crontab or /etc/cron.d/
0 */6 * * * root /usr/bin/python3 /home/agents/workspace/scripts/kilocode-model-sync.py >> /var/log/kilocode-sync.log 2>&1
```

## Related\n- `kiicode-model-selector` — the primary skill for model selection, aliases, and config structure (note: user-owned, cannot be auto-patched)\n- `references/stale-model-cleanup-session.md` — full Aug 28 session log\n- **API Key Loading in General Scripts** — Scripts that access the KiloCode API directly (not through Hermes tools) must properly load the API key from the profile's .env file. Simply checking that KILOCODE_API_KEY is set in the environment is insufficient if the script doesn't source the .env file. Always verify that scripts either:\n  1. Source the .env file: `source /home/successbrian/.hermes/profiles/altair/.env`\n  2. Or use Hermes tools that handle key loading automatically\n  3. Or explicitly read the key from the .env file in the script\n