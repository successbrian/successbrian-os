---
name: kilocode-model-selector
description: Unified KiloCode gateway model selector — daily sync + /model command for all agents
version: 1.0.0
category: devops
tags: [kilocode, models, gateway, fallback, deepseek, hermes]
author: Altair
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# kilocode-model-selector

Unified KiloCode gateway model management for the entire agent fleet.

## Features

1. **Daily 5am CT sync** — Fetches free/paid models from KiloCode API, writes shared config
2. **`/model` command** — Lists free models, switches current model, shows aliases
3. **Fallback chain** — Nemotron 3 Ultra free → kilo-auto/free (DeepSeek Pro removed 2026-12-05; agents' primary is Sonic)
4. **Shared config** — All agents read `/home/agents/workspace/config/kilocode-gateway.json`

## Files

| Path | Purpose |
|------|---------|
| `/home/agents/workspace/scripts/kilocode-model-sync.py` | Daily sync script |
| `/home/agents/workspace/scripts/model-selector.py` | `/model` command implementation |
| `/home/agents/workspace/config/kilocode-gateway.json` | Shared model config |
| Cron: `KiloCode Gateway Model Sync (5am CT daily)` | Runs sync daily at 5am CT |

## Quick Start

```bash
# In any Hermes session, use /model:
/model                    # Show current model + free options
/model list              # List all free models
/model use nemotron-ultra-free  # Switch to Nemotron 3 Ultra free
/model use deepseek-pro  # RETIRED — DeepSeek removed 2026-12-05
/model use kilo-auto-free  # Use auto-rotating free router
/model status            # Show full config status
```

## ⚠️ DeepSeek REMOVED (Brian's ruling, 2026-12-05)

The DeepSeek cloud API is removed from the ecosystem. Sonic is the base model. The old InstantlyClaw DeepSeek standing order is retired with the lane: there is no DeepSeek key, balance, or billing to manage or stay silent about.

## Fallback Logic

```
Primary:    sonic/qwen-a3b (local) — agents' base model
    ↓
Fallback:   nvidia/nemotron-3-ultra-550b-a55b:free  (always free)
    ↓
Router:     kilo-auto/free                    (rotates through free models)
```

## Current State (Aug 31, 2026 sync): DeepSeek funded (DEEPSEEK_FUNDED=true) — SUPERSEDED 2026-12-05: DeepSeek removed; ignore DEEPSEEK_FUNDED. Config `model_aliases.current` drifted to `minimax/minimax-m2.7:free` (sync script PRESERVES the prior `current` value, so it carries drift forward — it does not reset to the documented default). Documented active default remains `nvidia/nemotron-3-super-120b-a12b:free`; best-reasoning pick is `nvidia/nemotron-3-ultra-550b-a55b:free`. 21 free models = 16 true `:free` + 4 kilo-auto routers + `openrouter/free`. `tencent/hy3:free` confirmed gone from both free AND paid lists.

## Agent Integration

All agents should:
1. Read config from `/home/agents/workspace/config/kilocode-gateway.json`
2. Use `model_aliases.current` as the active model
3. On startup, verify model is in free_models list (or primary if funded)
4. Log fallback events to knowledge bridge

### Agent-Callable Tool (kilocode_model_list / kilocode_model_use / kilocode_model_status)

Agents **must use the Hermes tool**, not the CLI. Add `toolsets: ["kilocode"]` to agent profile.

| Tool | Purpose |
|------|---------|
| `kilocode_model_list` | List models: `{"free_only": true}` |
| `kilocode_model_use` | Switch model: `{"model": "nemotron-ultra-free"}` (accepts aliases) |
| `kilocode_model_status` | Full gateway status (config, counts, all models, aliases) |
| `kilocode_model_sync` | Trigger fresh sync from KiloCode gateway |

**Aliases supported:** `deepseek-pro`, `nemotron-ultra-free`, `nemotron-super-free`, `kilo-auto-free`, `ling-flash-free`, `step-flash-free`, `kat-coder-free`, `north-mini-code-free`, `laguna-s-free`, `laguna-xs-free`, `laguna-m-free`, `current`, `penny`, `morpheus`

### Penny / Morpheus Aliases

The Kilo gateway also supports `penny` and `morpheus` as model aliases for the QLoRA training pipeline:

| Alias | Base Model | Quant | VRAM | Task |
|-------|-----------|-------|------|------|
| `penny` | Qwen 2.5 7B Q6 | Q6 | ~8GB | Bulk extraction (directory listings, simple pages) — ~80% of tasks |
| `morpheus` | Qwen 2.5 14B Q6 | Q6 | ~11GB | Complex extraction (LinkedIn, obituaries, complex pages) — ~20% of tasks |

**Ratio:** 1 Penny instance : 1 Morpheus instance. Penny reads 40 pages in the time Morpheus analyzes 2-3 chunks.

**Task classification:** linkedin.com → morpheus, directory pages → penny

### Tool Implementation Notes (Jul 24, 2026)

- **Config path:** `/home/agents/workspace/config/kilocode-gateway.json` (NOT `kilocode_models.json`)
- **Filter bug fixed:** API returns `architecture: null` for all models — filter checks `if arch in exclude_archs` which matches `None in [...]` → `False`. Fixed by checking `and `arch in exclude_archs``.
- **Tool location:** `/home/successbrian/.hermes/hermes-agent/tools/kilocode_model_selector.py` (uses subprocess to call model-selector.py)
- **Toolset registration:** Added `"kilocode"` toolset in `/home/successbrian/.hermes/hermes-agent/toolsets.py` with 5 tools

## Configuration

DeepSeek primary is permanently disabled (removed 2026-12-05); the DEEPSEEK_FUNDED toggle is retired.

## Cron Schedule

```
0 */6 * * *  # Every 6 hours (kilocode-model-sync — syncs free model list)
30 */6 * * * # Every 6 hours offset (model-fallback-discovery — writes fallback config)
0 8 * * *    # Daily 8am report to Brian
```

**Why 6-hourly, not daily:** Free models change every 2-3 days. `kat-coder-pro-v2.5:free` went paid between Jul 24-27. `nemotron-3-nano-omni:free` appeared in the same window. See `references/free-model-volatility.md` for the full multi-provider fallback chain and discovery architecture.

**Script locations:**
- `/home/agents/workspace/model_fallback_discovery.py` — 6-hourly fallback discovery (no_agent cron)
- `/home/agents/workspace/scripts/kilocode-model-sync.py` — model sync script
- `/home/agents/workspace/config/kilocode-gateway.json` — shared model config

## Hermes Gateway Fallback Configuration

The gateway's `config.yaml` must route through the fallback chain:

```yaml
model:
  provider: deepseek           # Primary — funded API
fallback_providers:
  - openrouter                 # KiloCode free models via OpenRouter
  - ollama-cloud               # Ollama Cloud free models
```

Set via CLI (config file is write-protected):
```bash
hermes config set model.provider deepseek
hermes config set fallback_providers '["openrouter","ollama-cloud"]'
```

## Pitfall: `kilo/` Model Prefix Causes HTTP 404 on Every Cron Job (Aug 14, 2026)

**What happened (Aug 12-14, 2026):** The DealsDesk cron fleet went silent for 2 days. Every LLM cron job (dealsdesk-cycle, daily, huddles, flip-sourcing, ebay-typo-sniper, DDR5 pricing, etc.) failed with `HTTP 404: The requested model 'kilo/nvidia/nemotron-3-super-120b-a12b:free' does not exist`, then hung "waiting for non-streaming API response" until the 600s cron idle timeout.

**Root cause:** Model strings in config.yaml + jobs.json carried a `kilo/` prefix (`kilo/nvidia/nemotron-3-super-120b-a12b:free`). Hermes' `_prepend_vendor()` passes any name containing `/` through **as-is** — the raw `kilo/nvidia/...` string went to api.kilo.ai and 404'd. The API only accepts `nvidia/nemotron-3-super-120b-a12b:free` (no `kilo/`). The `kilocode-model-optimizer-daily` job introduced it: it sets `model.default` to free kilocode models but never updates `model.provider`, and something prepended `kilo/` to job models.

**Second bug in the same window:** config.yaml had `provider: deepseek` with a kilocode default (`nvidia/...:free`) → HTTP 400 "The supported API model names are deepseek-v4-pro or deepseek-v4-flash". Oliabo-lead had 908 of these.

**Detection signals:**
- `errors.log` shows `NotFoundError ... model=kilo/nvidia/...` or `HTTP 400 ... you passed nvidia/nemotron...:free`
- All cron jobs in a profile fail with `TimeoutError: idle for 604s (limit 600s)`
- `successbrian_outbox` shows 1 dealsdesk msg/24h instead of the usual 5-10

**Fix:**
1. Strip `kilo/` prefix from model strings: `sed -i 's|kilo/nvidia/|nvidia/|g'` on jobs.json + config.yaml
2. When default model is a kilocode free model, provider MUST be `kilocode` and base_url MUST be `https://api.kilo.ai/api/gateway`:
   - `hermes config set model.provider kilocode`
   - `hermes config set model.base_url https://api.kilo.ai/api/gateway`
3. The cron scheduler re-reads jobs.json + config.yaml every tick — no gateway restart needed; next tick picks up the fix.
4. Patch the optimizer job prompt so it also sets provider+base_url when switching defaults (do NOT only set model.default).

**Verification:** `curl -s https://api.kilo.ai/api/gateway/chat/completions -H "Authorization: Bearer $KILOCODE_API_KEY" -d '{"model":"nvidia/nemotron-3-super-120b-a12b:free","messages":[{"role":"user","content":"ping"}],"max_tokens":5}'` → expect HTTP 200 (NOT 404).

**Prevention:** Model strings must NEVER carry a `kilo/` prefix — the provider field handles routing, not a name prefix. When the optimizer job sets a free default, it must set provider+base_url atomically.

## Pitfall: Pinned Models Going Subscription

**What happened (Jul 27, 2026):** Cron jobs (`searxng-raw-consumer`, `a2a-altair-collab-check`, `edina-quick-find`, `edina-adjacent-find`) were pinned to `kimi-k2.7-code` on Ollama Cloud. That model started requiring a paid subscription (HTTP 403). The 403 errors crashed the Python interpreter. systemd SIGKILL'd the process. Restart loop hit 1,569 attempts because a lingering PID (44777) blocked the new instance.

**Symptoms:** Gateway shows `activating (auto-restart)` in systemd. Jobs fail with `PermissionDeniedError`. Restart counter climbs into thousands.

**Fix:**
1. `sudo systemctl stop <gateway-service>` (may need `disable` if duplicate process exists)
2. Kill lingering PIDs: `ps aux | grep hermes.*altair`
3. Update config to use deepseek primary with fallback chain
4. Remove broken model from any cron job model overrides
5. Run `kilocode_model_sync` to refresh free model list
6. Restart gateway

**Prevention:** Never pin cron jobs to a single model without a fallback chain. Use `kilo-auto/free` or the provider fallback list.

> **Note:** Node Zero runs Mavity as a custom Flask app, not a standard Hermes gateway. The `/model` command is handled by Mavity's Flask app, not by Hermes CLI. See `references/mavity-nodezero-gateway.md` for the Node Zero setup. Kilo Code is a remote provider (`https://api.kilo.ai/api/gateway`), not a local proxy.

## Pitfall: Confusing Local Ollama Proxy with Kilo Code Remote Provider

**What happened (Aug 2, 2026):** The local Ollama-compatible proxy on port 11436 was confused with the Kilo Code remote provider. An agent configured enrichment-specialist, Lyra, and Mavity to use `http://localhost:11436` as the `base_url`, treating it as the Kilo Code endpoint. This is wrong — port 11436 is a local Ollama proxy that routes to openrouter/free, NOT the Kilo Code provider.

**Symptoms:** Agent profiles show `provider: kilocode` but `base_url: http://localhost:11436` in config.yaml. Hermes model picker shows Kilo Code as unavailable or returns errors. Mavity's `_call_ai` function sends requests to the wrong endpoint.

**Root cause:** The `kilo_gateway` metadata section in config.yaml (port 11436, ollama_fallback) is custom metadata for the enrichment specialist's internal use — it is NOT the Hermes model provider configuration. The Hermes model provider is configured in the `model` section of config.yaml.

**Fix for agent profiles (enrichment-specialist, Lyra, etc.):**
1. In `config.yaml`, set the `model` section to use `provider: kilocode` WITHOUT a `base_url` pointing to localhost
2. Set `KILOCODE_API_KEY` in the profile's `.env` file
3. The `kilo_gateway` metadata section can remain for internal routing but should not be confused with the Hermes model provider

```yaml
# CORRECT — model section uses remote Kilo Code provider
model:
  api_key: ''
  provider: kilocode
  default: kilo-auto/free
  reasoning: ''

# The kilo_gateway section below is custom metadata, NOT the Hermes provider config
kilo_gateway:
  enabled: true
  provider: kilocode
  base_url: https://api.kilo.ai/api/gateway  # Remote API, not localhost
  api_key_env: KILOCODE_API_KEY
  default_model: kilo-auto/free
```

**Fix for Mavity on Node Zero:**
1. Set `KILO_GATEWAY_URL=https://api.kilo.ai/api/gateway` in the systemd service (NOT `http://localhost:11436`)
2. Set `KILO_API_KEY` to the real API key (not dummy)
3. Restart: `systemctl daemon-reload && systemctl restart mavity`

**Prevention:** Kilo Code is a remote LLM provider at `https://api.kilo.ai/api/gateway`. The local port 11436 is an Ollama-compatible proxy for openrouter/free models — it is NOT Kilo Code. Never set `base_url: http://localhost:11436` for the Kilo Code provider.

## Pitfall: Mavity `/model` Command Not Showing Kilo Code Gateway

**What happened (Aug 2, 2026):** Mavity's `/model` command didn't show the Kilo Code gateway. The Flask app had no `/model` command handler — it fell through to DeepSeek as a conversation message. The remote Kilo Code API URL was also not configured in Mavity's `_call_ai` function.

**Symptoms:** Typing `/model` on Mavity returns "unknown command" or sends the text to DeepSeek instead of listing models.

**Fix:**
1. Add a `/model` command handler to Mavity's Flask app (`/opt/mavity/mavity_app.py`) that queries the remote Kilo Code API first, then falls back to listing known models
2. Update `_call_ai` to use the remote Kilo Code API URL (`https://api.kilo.ai/api/gateway`) instead of a local proxy
3. Set `KILO_GATEWAY_URL=https://api.kilo.ai/api/gateway` env var in the Mavity systemd service
4. Set `KILO_API_KEY` to the real API key (not dummy)
5. Restart Mavity: `systemctl daemon-reload && systemctl restart mavity`

**Prevention:** When setting up Kilo Code for Mavity on Node Zero, use the remote API endpoint (`https://api.kilo.ai/api/gateway`), NOT the local Ollama proxy (`http://localhost:11436`). Kilo Code is a remote provider, not a local proxy.

## Pitfall: n8n v2.x API Key Authentication Changed
## Pitfall: n8n v2.x API Key Authentication Changed

**What happened (Aug 2, 2026):** The `N8N_API_KEY` environment variable format changed in n8n v2.x. The old API key stored in the database is a plain string, but n8n v2.x expects JWT tokens signed with the instance's secret key. Setting `N8N_API_KEY` in the systemd service and `apiKey` in the config file does NOT enable API auth in v2.x — the key must be a valid JWT.

**Symptoms:** All n8n API requests return `{"status":"error","message":"Unauthorized"}` even with the correct API key value. GET requests also fail.

**Fix (two approaches):**
1. **Generate a valid JWT token** using n8n's internal signing key (not the encryption key). The user ID for the API key owner can be found in the `user_api_keys` table. The JWT must have `sub`, `iss`, `aud`, `jti`, `iat`, `exp` claims signed with n8n's JWT secret.
2. **Direct SQLite insert** — bypass the API entirely and insert workflow JSON directly into the `workflow_entity` table in `/root/.n8n/database.sqlite`. Workflows will load when n8n restarts or when accessed via the editor.

**Prevention:** When deploying n8n workflows programmatically in v2.x, use the SQLite direct insert approach or generate JWT tokens via n8n's internal CLI. Do not rely on `N8N_API_KEY` env var for v2.x API auth.

## Pitfall: `model-health-check.py` Fails in Cron (No API Key)

**What happened:** The `model-health-check.py` script reads the KiloCode API key via `get_kilocode_key()`, which only checked `config.yaml`'s `model.api_key` (often empty) and the `KILOCODE_API_KEY` env var. In cron environments the env var is unset, so the script errored with "No KiloCode API key found" and produced no output.

**Fix:** Patched `get_kilocode_key()` to also read from the Hermes profile `.env` file (`/home/successbrian/.hermes/profiles/altair/.env`) as a fallback before checking the env var. The `.env` file contains `KILOCODE_API_KEY=` which `kilocode-model-sync.py` already reads correctly.

**Prevention:** Any script that needs the KiloCode key should read from `.env` first, then env var, then config.yaml — matching the pattern in `kilocode-model-sync.py`.

## Related
- `references/mavity-nodezero-gateway.md` — Mavity on Node Zero: local Kilo Code gateway, `/model` command, SSH access

## Free Models (as of 2026-08-26)

### True Free Models (16 — `:free` suffix)
- `nvidia/nemotron-3-ultra-550b-a55b:free` — 1M ctx, 64k max ⭐ **BEST REASONING**
- `nvidia/nemotron-3-super-120b-a12b:free` — 262k ctx, 262k max ⭐ **ACTIVE DEFAULT**
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` — 256k ctx, 64k max
- `nvidia/nemotron-3.5-lightning:free` — 1M ctx, 64k max 🆕
- `nvidia/nemotron-3.5-content-safety:free` — 128k ctx, 8k max 🆕
- `stepfun/step-3.7-flash:free` — 262k ctx, 262k max
- `cohere/north-mini-code:free` — 256k ctx, 64k max
- `poolside/laguna-s-2.1:free` — 262k ctx, 32k max
- `poolside/laguna-xs-2.1:free` — 262k ctx, 32k max
- `liquid/lfm-2.5-2.6b:free` — 65k ctx, 8k max (BACK in free list Aug 19; ctx re-reported 65k Aug 27)
- `dots-studio/dots-3-note-preview:free` — 512k ctx, 461k max 🆕 (Aug 17)
- `thinkingmachines/inkling:free` — 1M ctx, 262k max 🆕 (Aug 22)
- `thinkingmachines/inkling-small:free` — 1M ctx, 262k max 🆕 (Aug 22)
- `minimax/minimax-m3:free` — 1M ctx, 1M max 🆕 (Aug 26)
- `minimax/minimax-m2.7:free` — 196k ctx, 196k max 🆕 (Aug 26)
- `inclusionai/ling-3.0-flash-fin:free` — 262k ctx, 32k max 🆕 (Aug 27; ling flash family back on free as "flash-fin")

### Auto-Routers (4)
- `kilo-auto/frontier` — 1M ctx, 128k max 🆕
- `kilo-auto/balanced` — 1M ctx, 64k max 🆕
- `kilo-auto/efficient` — 1M ctx, 64k max 🆕
- `kilo-auto/free` — 256k ctx, 10k max

### OpenRouter Free (1)
- `openrouter/free` — 200k ctx

### Dropped Since Jul 27
- ~~`kwaipilot/kat-coder-pro-v2.5:free`~~ — went paid Jul 24-27
- ~~`inclusionai/ling-3.0-flash:free`~~ — replaced by ling-3.0-tiny
- ~~`poolside/laguna-m.1:free`~~ — removed from free tier
- ~~`inclusionai/ling-3.0-tiny:free`~~ — DROPPED from API entirely Aug 13 (confirmed absent Aug 27 sync)
- ~~`z-ai/glm-5.2:free`~~ — went paid Aug 19
- ~~`tencent/hy3:free`~~ — REMOVED from API entirely Aug 31 (absent from both free and paid lists in Aug 31 sync)

> **Count note (Aug 31):** sync reports 21 free models = 16 true `:free` + 4 kilo-auto routers + `openrouter/free`. The Aug 27 figure of 22 (17 true `:free`) dropped by one when `tencent/hy3:free` was removed from the API.