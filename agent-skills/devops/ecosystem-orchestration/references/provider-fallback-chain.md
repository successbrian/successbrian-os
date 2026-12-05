# Provider Fallback Chain Reference (UPDATED Aug 23, 2026)

## Current Chain — FreeLLMRouter as Primary Mechanism

The **FreeLLMRouter** (`/home/successbrian/free_llm_router.py`) is now the **primary fallback mechanism** for all agents. It autonomously manages provider chains with intelligent model selection.

```python
from free_llm_router import FreeLLMRouter, SyncRouter

# Async agents
async with FreeLLMRouter() as router:
    # Auto-selects best free model
    best = router.select_best_model(capability="code", prefer_no_key=True)
    # Returns: Nemotron 3 Ultra (1M context, LOCAL ONLY, no key)
    
    # Auto-fallback chain
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")

# For sync scripts
with SyncRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = router.quick_chat("Write Python fibonacci", model_id="nvidia/nemotron-3-ultra:free")
```

---

## FreeLLMRouter Fallback Chains (Automatic)

The router manages fallback chains per model automatically:

| Primary Model | Fallback Chain |
|---------------|----------------|
| `kilo-auto/free` | `openrouter/free` → `groq/llama-3.3-70b-versatile` → `gemini-2.5-flash` |
| `openrouter/free` | `kilo-auto/free` → `groq/llama-3.3-70b-versatile` → `gemini-2.5-flash` |
| `nvidia/nemotron-3-ultra:free` | `gemini-2.5-flash` → `openrouter/free` |
| `groq/llama-3.3-70b-versatile` | `kilo-auto/free` → `openrouter/free` → `gemini-2.5-flash` |
| `gemini-2.5-flash` | `groq/llama-3.3-70b-versatile` → `kilo-auto/free` |
| `deepseek/deepseek-r1:free` | `gemini-2.5-flash` → `kilo-auto/free` |
| `cloudflare/llama-4-scout` | `gemini-2.5-flash` → `openrouter/free` |

**Auto-selection priority (when no model specified):**
1. `kilo-auto/free` (no key, local only)
2. `openrouter/free` (needs key)
3. `groq/llama-3.3-70b-versatile` (needs key)
4. `gemini-2.5-flash` (needs key)
5. `nvidia/nemotron-3-ultra:free` (no key, local only)

---

## Updated Provider Chain (FreeLLMRouter as Primary)

```
FreeLLMRouter (auto) → Groq → Google AI → OpenRouter → Cloudflare → DeepSeek → Google Antigravity
```

When any provider fails (402/429/5xx), FreeLLMRouter automatically falls back through the chain.

---

## FreeLLMRouter Integration in Agents

```python
# For async agents (Altair, Meghan, etc.)
from free_llm_router import FreeLLMRouter

async with FreeLLMRouter() as router:
    # Auto-select best model for capability
    best = router.select_best_model(capability="code", prefer_no_key=True)
    # Returns: Nemotron 3 Ultra (1M context, LOCAL ONLY, no key)
    
    # Auto-fallback chain handles failures
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")

# For sync scripts (cron jobs, scripts)
with SyncRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = router.quick_chat("Write Python fibonacci", model_id="nvidia/nemotron-3-ultra:free")
    review = router.code_review(code)
```

---

## Updated Provider Chain (FreeLLMRouter as Primary)

```
FreeLLMRouter (auto) → Groq → Google AI → OpenRouter → Cloudflare → DeepSeek → Google Antigravity
```

When any provider fails (402/429/5xx), FreeLLMRouter automatically falls back through the chain.

---

## Error Codes and Meanings

| Code | Meaning | Resolution |
|------|---------|------------|
| 402 | Provider balance exhausted | Failover to next provider |
| 429 | Rate limit exceeded | Wait for quota reset or failover |
| 5xx | Service error | Failover immediately |

---

## Groq Free Tier Details

- **Limit:** 14,400 requests/day
- **Model:** Qwen3 32B
- **No credit card required**
- **Good for:** Cron jobs, nightly shifts, pipeline work
- **Bad for:** High-volume creative work

## KiloCode / Poolside

- **Balance check:** Run a test call, check credits after
- **$5-10** typically resets enough for daily work
- Falls back gracefully if balance hits -$0.02

## DeepSeek API Key

Required for Tier A agents. Stored in `.env` or loaded via `dotenv`.

```bash
# Load in Python scripts
from hermes_tools import load_env_vars
load_env_vars(override=False)  # Doesn't overwrite existing values
```

## Monitoring Provider Health

```sql
-- Check recent failures
SELECT agent_name, error_message, logged_at 
FROM altair.system_logs 
WHERE error_message ILIKE '%402%' OR error_message ILIKE '%429%'
ORDER BY logged_at DESC LIMIT 20;
```

---

## Automated Free Model Discovery (Deployed Jul 27)

**Problem:** KiloCode free models change every few days. `kimi-k2.7-code` went paid on Ollama Cloud, crashing all cron jobs with 403s. Gateway froze for 1,569 restart cycles.

**Solution:** Two-tier discovery system.

### model_fallback_discovery.py

Runs every 6 hours (at :30). Syncs KiloCode gateway models, discovers free models from Ollama Cloud and local Ollama, writes `fallback_models.json`. Currently tracking ~9 free KiloCode models from 8 providers.

### kilocode-model-sync cron

Runs every 6 hours (at :00) — refreshes free model list from KiloCode gateway via `kilocode_model_sync` tool. Offsets by 30 min from the discovery script so models are fresh when scanned.

### daily-free-model-report cron

Runs at 8am daily — reads the latest fallback_models.json and delivers a 5-line report to Brian via outbox: how many free models, which is best, any changes from yesterday.

### Current Fallback Chain (Gateway Config)

```yaml
provider: deepseek  # Primary
fallback_providers:
  - openrouter       # KiloCode free models (poolside, nvidia, etc.)
  - ollama-cloud     # Ollama Cloud free tier
  - deepseek         # Retry DeepSeek
```

### Local Ollama Models (17 available)

Best local fallbacks: `gemma4:31b`, `deepseek-r1:32b`, `qwen2.5-coder:32b`. Penny/Morpheus will join when fine-tuning completes.

---

## Failover Pattern

Never hardcode a single provider. Always use the chain:

```python
PROVIDERS = [
    ("deepseek", "deepseek-chat"),
    ("kilocode", "poolside/laguna-m.1"),
    ("gemini", "gemini-2.0-flash"),
    ("groq", "qwen-qwq-32b"),
]

for provider, model in PROVIDERS:
    try:
        result = call_provider(provider, model, prompt)
        break  # Success, stop trying
    except (RateLimitError, InsufficientCreditsError):
        continue  # Try next provider
```

---

## Free LLM API Reference (verified Aug 23, 2026)

| Provider | Free Tier | Best Model | Rate Limit | Credit Card |
|----------|----------|------------|------------|-------------|
| Groq | Permanent | Qwen3 32B | 14,400 req/day | No |
| Google Gemini | Permanent | Gemini 2.5 Flash | 1,500 req/day | No |
| KiloCode | Permanent | Nemotron 3 Ultra | ~200 req/hr | No |
| OpenRouter | Free models | Various | Varies by model | No |
| DeepSeek | Paid only | V4 Pro | N/A | Yes |

Source: github.com/open-free-llm-api/awesome-freellm-apis (134+ free APIs, updated daily)