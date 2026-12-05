# Model Fallback Discovery System

Built Jul 27, 2026. Daily system that discovers free models from KiloCode gateway, Ollama Cloud, and local Ollama, then updates the Hermes fallback chain.

## Architecture

```
kilocode-model-sync (every 6h :00)     model-fallback-discovery (every 6h :30)
        ↓                                        ↓
Sync free model list                     Scan all 3 providers
from KiloCode gateway                    Write fallback_models.json
        ↓                                        ↓
daily-free-model-report (8am daily) → delivers to Brian's Telegram
```

## Fallback Chain Priority

1. **DeepSeek** (primary) — `deepseek-v4-pro`, funded
2. **OpenRouter via KiloCode** — `kilo-auto/free` auto-routes to best available free model
3. **Ollama Cloud** — external cloud models, filter out subscription-required
4. **Local Ollama** — gemma4:31b, deepseek-r1:32b, qwen2.5-coder:32b

## Key Files

- `/home/agents/workspace/model_fallback_discovery.py` — discovery script
- `/home/successbrian/.hermes/profiles/altair/fallback_models.json` — cached model list
- `/home/agents/workspace/config/kilocode-gateway.json` — KiloCode model registry

## Cron Jobs

| Job ID | Name | Schedule | Purpose |
|--------|------|----------|---------|
| `f9bb8cf8d862` | kilocode-model-sync | `0 */6 * * *` | Sync free model list |
| `0461649a52e0` | model-fallback-discovery | `30 */6 * * *` | Discover all providers |
| `ed4407382df7` | daily-free-model-report | `0 8 * * *` | Report to Brian |

## Hermes Config

```
model:
  provider: deepseek
fallback_providers:
  - openrouter
  - ollama-cloud
```

## Pitfall: Subscription Models in Cache

Ollama Cloud's model cache includes BOTH free and subscription models. `kimi-k2.7-code` appeared in the cache but required a paid subscription, causing 403 errors that crashed the gateway.

**Fix:** Filter known subscription models from the cache. The discovery script maintains a `broken` blacklist.

## Pitfall: Free Models Change Often

KiloCode free model availability changes every few days. A weekly sync is NOT enough.

**Fix:** 6-hourly sync + daily report to Brian. The `kilo-auto/free` router automatically picks the best available free model regardless of which specific models are free at the moment.

## Current Free Models (as of Jul 27, 2026)

9 free models on KiloCode:
- nvidia/nemotron-3-super-120b-a12b:free (current best)
- nvidia/nemotron-3-ultra-550b-a55b:free
- nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
- poolside/laguna-m.1:free
- poolside/laguna-s-2.1:free
- poolside/laguna-xs-2.1:free
- inclusionai/ling-3.0-flash:free
- cohere/north-mini-code:free
- stepfun/step-3.7-flash:free
