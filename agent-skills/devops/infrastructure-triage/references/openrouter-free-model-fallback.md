# OpenRouter Free Model Fallback Chain (Aug 2026)

## Context

DeepSeek API keys frequently hit 402 (Payment Required) due to billing exhaustion. The KiloCode gateway is unreliable. The ecosystem needs a fully free, no-billing fallback chain.

## OpenRouter Free Model Chain (Aug 2026)

| Model | Provider | Context | Notes |
|-------|----------|---------|-------|
| `nvidia/nemotron-3-ultra-550b-a55b:free` | OpenRouter | 1M tokens | Best for code/large context |
| `nvidia/nemotron-3-super-120b-a12b:free` | OpenRouter | 1M tokens | Strong reasoning |
| `z-ai/glm-5.2:free` | OpenRouter | 128K tokens | Good general purpose |
| `poolside/laguna-s-2.1:free` | OpenRouter | 128K tokens | Code-specialized |

## Profile Config Pattern

Add to each profile's `config.yaml`:

```yaml
fallback_model:
  api_key: ''
  base_url: ''
  fallback_chain:
    - model: nvidia/nemotron-3-ultra-550b-a55b:free
      provider: openrouter
    - model: nvidia/nemotron-3-super-120b-a12b:free
      provider: openrouter
    - model: z-ai/glm-5.2:free
      provider: openrouter
    - model: poolside/laguna-s-2.1:free
      provider: openrouter
  max_retries: 3
  model: ''
  provider: openrouter
  timeout: 120
fallback_providers: '["openrouter", "nous", "deepseek", "custom"]'
```

## Cron Job Config Pattern

Update cron jobs to use OpenRouter as primary:
```json
{
  "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
  "provider": "openrouter",
  "base_url": null
}
```

## Prerequisites

- `OPENROUTER_API_KEY` in `/home/successbrian/.hermes/.env`
- OpenRouter account with free tier access

## Deployment (Aug 22-24, 2026)

Applied to 25+ profiles and 60+ cron jobs:
- altair, gotbackup, lead-enricher, dead-mlm, arbitrage-scout, deal-desk-web, dealsdesk, vera, real-estate-lead, muncheye, lyra, oliabo-lead, blog-specialist, trafficstreemz, instagram-scraper, ai-scout, blood-sugar-scout, blog-lead-scout, business-credit-scout, crypto-scout, forex-scout, options-trading-scout, altair-cron, bundle-scout, mavity, onetrade, vault-reader, mavity-zero, lead-capture-specialist, monetization-specialist, analytics-specialist, memoryplace, and all 15 oliabo-* profiles