# DeepSeek API Fallback — 3-Layer Defense (UPDATED Aug 23, 2026)

The entire ecosystem depends on DeepSeek API. When credits run out or the key expires, everything stops. This is the survival plan.

## Layer 0: Free LLM Router (NEW — Primary Fallback Mechanism)

**FreeLLMRouter** (`/home/successbrian/free_llm_router.py`) — Autonomous multi-provider router with zero API keys required for Kilo gateway models. Deployed as the **primary fallback mechanism** across all agents.

```python
from free_llm_router import FreeLLMRouter, SyncRouter

# For async agents
async with FreeLLMRouter() as router:
    # Auto-selects best free model (prefers no-key models)
    best = router.select_best_model(capability="code", prefer_no_key=True)
    # Returns: Nemotron 3 Ultra (1M context, LOCAL ONLY, no key)
    
    # Auto-fallback chain: kilo-auto/free → openrouter/free → groq/llama-3.3-70b-versatile → gemini-2.5-flash
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")

# For sync scripts (cron jobs, scripts)
with SyncRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = router.quick_chat("Write Python fibonacci", model_id="nvidia/nemotron-3-ultra:free")
    review = router.code_review(code)
```

**Key Features:**
- **No API keys required** for 11 Kilo gateway models (Nemotron 3 Ultra 1M ctx, Nemotron 3 Super 128K, etc.)
- **Auto-selects best model** based on capability, context needs, and key preference
- **Automatic fallback chains** across 7 providers (Kilo → OpenRouter → Groq → Google AI → Cloudflare → DeepSeek → Google Antigravity)
- **Local-only flag** on Kilo models (only works on K11-Alpha network/Tailscale)
- **Sync + Async support** for both agents and cron scripts
- **Structured output** with relevance scoring (D+A+M+R), code snippets, confidence levels
- **Fallback chains** with automatic retry on 402/429/5xx errors
- **PostgreSQL-backed domain reputation** + **lexicon weight learning** (EMA)
- **AnythingLLM workspace ingestion** for high-value results

---

## Layer 1: Free LLM Router (Primary Fallback)

The **FreeLLMRouter** is now the **primary fallback mechanism** for all agents. It replaces the old manual provider chain with an autonomous, intelligent router.

**Models Available Without Any API Keys (11 Kilo Gateway Models — LOCAL ONLY):**

| Model | Context | Best For |
|-------|---------|----------|
| `kilo-auto/free` | 32K | Auto-routing to best free |
| `nvidia/nemotron-3-ultra:free` | **1,000,000** | Large repos, long reasoning |
| `nvidia/nemotron-3-super:free` | 128K | General reasoning, coding |
| `inclusionai/ling-3.0-flash:free` | 32K | Agentic tasks, tool use |
| `poolside/laguna-s-2.1:free` | 32K | Code generation |
| `poolside/laguna-xs-2.1:free` | 32K | Lightweight coding |
| `tencent/hy3:free` | 32K | Agentic workflows |
| `inclusionai/ling-2.6-1t:free` | 32K | Complex reasoning |
| `inclusionai/ling-2.6-flash:free` | 32K | Fast responses |
| `google/gemma-4-26b-a4b:free` | 32K | General purpose |
| `stepfun/step-3.7-flash:free` | 32K | Fast inference |

**⚠️ LOCAL ONLY:** These 11 models only work from K11-Alpha network (Tailscale/VPN). They will NOT work from external servers.

---

## Layer 1: Local Models (Zero API Dependency)

Once trained and deployed, local models handle everything except Meghan's 4am deep reasoning:

- GLM 4.7 Flash Q8 → coding, grading, agent tasks
- GPT-OSS 20B Q8 → reasoning, classification, analysis
- Qwen 2.5 7B → speed layer, triage, filtering

Training target: EVO-X2 (128GB LPDDR5X-8000, $1,499) trains both GLM and GPT-OSS simultaneously. Inference on GMKtec M6 Ultra ($384 all-in).

Once Layer 1 is deployed, API dependency drops to 1-3 calls/day (Meghan 4am eval only).

---

## Layer 2: Groq Free Tier (permanent, no credit card)

Best free API fallback. Covers everything if DeepSeek is down.

```
Provider:     Groq
Tier:         Free (permanent, no credit card required)
Rate limit:   14,400 requests/day, 30,000 tokens/min
Best model:   Qwen3 32B (strong reasoning, coding-capable)
Other models: Llama 3.1 8B, Llama 4 Scout, DeepSeek R1 Distill
Key:          Sign up at console.groq.com → free API key
```

Our usage: ~8-10 LLM calls per day (Meghan eval, dev cycle, bus reports). Groq's 14,400/day means we never hit the limit.

---

## Layer 3: KiloCode + Gemini (already configured)

Provider chain already exists in Hermes config. Used as last resort.

```
KiloCode free:   ~200 req/hr, various models via routing
Gemini free:     1,500 req/day (Flash), 60 req/min
                 Models: Gemini 2.5 Flash, Gemini 2.5 Pro (limited)
```

---

## Provider Chain (Updated — FreeLLMRouter Primary)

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

---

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