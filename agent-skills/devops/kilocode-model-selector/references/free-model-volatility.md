# Free Model Volatility — Full Multi-Provider Fallback Chain

Built July 27, 2026 after the `kimi-k2.7-code` subscription freeze took down the Altair gateway.

## Architecture

```
Primary:     DeepSeek API (deepseek-v4-pro)
   ↓ 403/429/529/connection failure
Fallback 1:  OpenRouter → KiloCode free models (kilo-auto/free)
   ↓ exhausted
Fallback 2:  Ollama Cloud free models (18 cached, broken filtered)
   ↓ exhausted
Fallback 3:  Local Ollama (gemma4:31b, deepseek-r1:32b, qwen2.5-coder:32b)
```

## Provider Endpoints

| Provider | Endpoint | Auth |
|----------|----------|------|
| DeepSeek | api.deepseek.com | DEEPSEEK_API_KEY |
| OpenRouter | openrouter.ai/api/v1 | OPENROUTER_API_KEY (in .bashrc) |
| Ollama Cloud | localhost:11436/v1 | Proxied by hermes-cloud-gateway |
| Local Ollama | localhost:11434 | None |

## KiloCode Gateway

Config: `/home/agents/workspace/config/kilocode-gateway.json`
- `deepseek_funded: true` — primary is DeepSeek
- `auto_free_router: kilo-auto/free` — auto-picks best free model
- `free_models` — currently 9 free (was 8 on Jul 24, gained nemotron-nano-omni, lost kat-coder-pro)
- Sync via `kilocode_model_sync` Hermes tool or `hermes -p altair kilocode model sync` CLI

## Known Broken Models

| Model | Provider | Issue | Date |
|-------|----------|-------|------|
| kimi-k2.7-code | Ollama Cloud | Requires paid subscription (403) | Jul 27 |
| kat-coder-pro-v2.5:free | KiloCode | Went paid | Jul 24-27 |

## Discovery Script

`/home/agents/workspace/model_fallback_discovery.py` — runs every 6 hours at :30
- Syncs KiloCode models
- Reads Ollama Cloud cache, filters broken
- Queries local Ollama for available models
- Writes `/home/successbrian/.hermes/profiles/altair/fallback_models.json`

## Hermes Config

```bash
hermes config set model.provider deepseek
hermes config set fallback_providers '["openrouter","ollama-cloud"]'
```

Config file is at `~/.hermes/profiles/altair/config.yaml` — write-protected, must use `hermes config`.
