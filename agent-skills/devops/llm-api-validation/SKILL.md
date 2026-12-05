---
name: llm-api-validation
description: Validate LLM APIs — setup, models, quotas, rate limits.
category: devops
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM API Validation & Testing

Class-level skill for validating, testing, and optimizing LLM API integrations across providers (Gemini, Groq, local models). Covers the full lifecycle: key setup → package install → model discovery → quota validation → rate limiting → production routing.

## When to Use

- First-time integration with a new LLM provider
- Rotating/migrating API keys
- Debugging quota/rate-limit errors
- Migrating between SDK versions (e.g., `google.generativeai` → `google.genai`)
- Validating model availability after provider updates
- Designing free-tier usage strategies
- Setting up rate limiters and quota monitors

## Core Workflow

### 1. Key Setup & Environment
```bash
# Add to .env (never commit keys)
echo "GEMINI_API_KEY=your_key" >> ~/.hermes/.env
echo "GROQ_API_KEY=your_key" >> ~/.hermes/.env
```

### 2. Package Installation (Virtual Env)
```bash
# Use project venv, not system python
/home/successbrian/.hermes/hermes-agent/venv/bin/pip3 install google-genai
# NOT google.generativeai (deprecated)
```

### 3. Model Discovery
```python
from google import genai
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
models = client.models.list()
for m in models:
    if "gemini" in m.name.lower():
        print(m.name, m.supported_actions)
```

### 4. Quota & Rate Limit Validation

**Quick test via REST (no SDK needed):**
```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"hi"}]}]}'
```

**Burst capacity test** (see `references/gemini-free-tier-limits.md` for full script):
Fire requests with staggered delays until 429. This reveals actual per-model limits vs published docs.

**Via SDK:**
```python
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Test",
    config={"max_output_tokens": 10}
)
# Check for 429 errors → quota exhausted
```

### 5. Rate Limiter Implementation
```python
class RateLimiter:
    def __init__(self, rpm=14, rpd=1400):  # Leave buffer
        self.rpm = rpm
        self.rpd = rpd
        self.requests = deque()
        self.daily_count = 0
    
    async def acquire(self):
        # Enforce RPM and RPD limits
        ...
```

## Provider-Specific Patterns

### Gemini (Google AI Studio)

| Aspect | Detail |
|--------|--------|
| **SDK** | `google-genai` (NOT `google.generativeai` — deprecated). Direct REST via `curl` or `requests` also works for quick testing. |
| **Free Tier** | **Per-model limits** (not shared across models). Empirically measured Aug 2026: 2.5 Flash ~6 req/burst (~10 RPM), 3.6 Flash ~7 req/burst (~7-10 RPM), 3.5 Flash ~15 req (~10-15 RPM but 503 overload risk). Combine all 3 in rotation → ~25 RPM total. See `references/gemini-free-tier-limits.md`. |
| **Current Models** | `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-2.5-pro` |
| **Deprecated/Dead** | `gemini-1.5-flash`, `gemini-1.5-pro` (gone). `gemini-2.0-flash`, `gemini-2.0-flash-lite` (shut down June 1, 2026). |
| **Auth** | API key from https://aistudio.google.com/apikey. Keys can go invalid silently — always test on first use. Key stored at `/vibecoder/.env` (primary) and `~/.hermes/.env` (fallback). |
| **Endpoint** | `generativelanguage.googleapis.com` |
| **Thinking Tokens** | 3.5 Flash generates ~172 thinking tokens even for trivial "hi" requests (94% overhead). 2.5 Flash and 3.6 Flash also use thinking tokens. Factor 2-10x token overhead for reasoning-heavy prompts. |
| **Key Check** | `curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash?key=$KEY"` — 200 + JSON = valid; 400 "API_KEY_INVALID" = dead key. A dead key can cause 429-like failures that are NOT really rate limits. Always validate the key FIRST before debugging rate limits. |
| **503 vs 429** | 3.5 Flash returns 503 ("experiencing high demand") not 429 when hitting limits — means the model is oversubscribed, not that YOUR quota is spent. Fall back to 2.5 or 3.6 when hitting 503s. |

### Groq
| Aspect | Detail |
|--------|--------|
| **SDK** | `groq` |
| **Free Tier** | 30 RPM, 14,400 RPD (was Llama 3.3 70B) |
| **Models (Sep 2026)** | `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`, `qwen/qwen3.6-27b`, `allam-2-7b`, `groq/compound`, `groq/compound-mini` (TTS: orpheus-*; audio: whisper-large-v3*). `llama-3.3-70b-versatile` and `mixtral-8x7b` are RETIRED from the catalog. |
| **Blocked-from-host gotcha** | `/models` returns 200 but `/chat/completions` can return **403 `error code: 1010`** = Cloudflare datacenter IP ban, NOT an invalid key. If you see 1010, the tier is unreachable from this host regardless of key validity — probe a completion, don't trust the model listing. |

### DeepSeek — REMOVED (2026-12-05)
DeepSeek cloud was removed from the ecosystem by Brian's ruling (2026-12-05). Sonic is the base model. Do not configure, validate, or route to the DeepSeek API.

### GMI Cloud (MiniMax)
| Aspect | Detail |
|--------|--------|
| **SDK** | OpenAI-compatible (`https://api.gmi-serving.com/v1`) + Anthropic-compatible (`/v1/messages`) |
| **Free Campaign** | "MiniMax Week" (Aug 24 – Sep 6 2026): MiniMax M3, M2.7, Speech 2.8, Music 3.0 free per-token for 14 days |
| **Model IDs** | `MiniMaxAI/MiniMax-M3` (frontier reasoning, 1M ctx, fp8), `MiniMaxAI/MiniMax-M2.7` (fast agents) |
| **THE CATCH** | GMI Cloud is PREPAID. Even "free" campaign models need a funded account — dashboard onboarding literally says "Top up $50 and get +$3 bonus credit to start using models." Free = token pricing waived, NOT free access: an initial deposit is required before any API call is served. |
| **H3 (video)** | NOT free — standard price, billed per request even during the campaign |

## Common Pitfalls & Fixes

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| `ModuleNotFoundError: google.generativeai` | Package not in venv | Use `venv/bin/pip3 install google-genai` |
| `404 model not found` | Model name deprecated | Use `gemini-2.0-flash` not `gemini-1.5-flash` |
| `429 quota exceeded` | Free tier exhausted | Wait for reset / add rate limiter / rotate to another model |
| `API_KEY_INVALID` | Old key silently expired. Returns 400 with "API key not valid" — can cause 429-like failures downstream. | Get new key from https://aistudio.google.com/apikey — keys can die without notice. **Always validate key first** when debugging rate limits: `curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash?key=$KEY"` |
| `NO TEXT` / empty response | 3.5 Flash safety filter blocks innocuous content (observed: "sysadmin who hasn't slept in 3 days"). Returns empty candidates array, no error message. | Use 2.5 or 3.6 Flash for creative/human-content tasks. 3.5 Flash is unreliable for poetry, humor, or any content touching human vulnerability. |
| `ModuleNotFoundError: google.genai` | Package not installed | `pip3 install google-genai` in venv |
| `404 model not found` (DeepSeek) | — | RETIRED: DeepSeek cloud removed 2026-12-05 |
| `AttributeError: 'list' object has no attribute 'text'` | Wrong response format | Check SDK version response structure |
| "Free" model returns auth / insufficient-balance / no-serve error | Prepaid inference cloud (GMI Cloud, OpenRouter): per-token price is $0 during a promo, but the platform won't serve ANY request until the account is funded | Top up the minimum initial deposit first ($50 on GMI Cloud). "Free tier" = waived token pricing, NOT waived access — verify account balance before debugging as a model/quota problem. See `references/free-tier-reality-aug2026.md`. |

## Rate Limiter Template (Production-Ready)

```python
# references/rate_limiter.py
import asyncio
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class RateLimitConfig:
    rpm: int = 8           # Conservative: empirical free tier is ~6-7 burst, ~10 RPM
    rpd: int = 1400        # requests per day (leave 100 buffer)
    tpm: int = 900_000     # tokens per minute (leave 100k buffer; watch thinking tokens)

class RateLimiter:
    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.requests = deque()
        self.daily_count = 0
        self.token_count = 0
        self.daily_reset = datetime.now().replace(hour=0, minute=0, second=0) + timedelta(days=1)
    
    async def acquire(self, estimated_tokens: int = 1000):
        now = time.time()
        
        # Daily reset
        if datetime.now() >= self.daily_reset:
            self.daily_count = 0
            self.token_count = 0
            self.daily_reset = datetime.now().replace(hour=0, minute=0, second=0) + timedelta(days=1)
        
        # Check daily limit
        if self.daily_count >= self.config.rpd:
            raise Exception(f"Daily limit ({self.config.rpd}) reached")
        if self.token_count + estimated_tokens > 50_000_000:  # 50M TPD buffer
            raise Exception("Daily token limit approaching")
        
        # Per-minute limit
        minute_ago = time.time() - 60
        while self.requests and self.requests[0] < time.time() - 60:
            self.requests.popleft()
        
        if len(self.requests) >= self.config.rpm:
            wait = 60 - (time.time() - self.requests[0])
            await asyncio.sleep(wait + 0.1)
        
        self.requests.append(time.time())
        self.daily_count += 1
        self.token_count += estimated_tokens
```

## Free-Tier Optimization Strategy

### Model Rotation (Gemini Free Tier)
```
# Rotate across all 3 Flash models to maximize free throughput (~25 RPM combined)
MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.6-flash"]
# Use 3.5 first (best quota), fall back to 2.5/3.6 on 429 or 503
```

### Request Batching (Critical)
```python
# ❌ BAD: 20 separate requests
for item in items:
    analyze(item)

# ✅ GOOD: 1 batched request
analyze_all(items, context="full codebase review")
```

### Google Search Grounding (Free Tier)

Gemini models can query Google for real-time web knowledge via grounding. Available on free tier (5,000 searches/month shared across all models).

**However, Google grounding is expensive (burns monthly quota). Use the 3-tier routing system instead:**

1. **Tier 3 (BARE):** Code/math/logic → straight to Gemini API, no search at all (free, unlimited)
2. **Tier 1 (DDGS):** Current/recent info → DDGS web search → feed results as context to Gemini → answer (free, unlimited)
3. **Tier 2 (GROUNDING):** Needs Google-quality search → queued for Brian/Altair manual processing (5,000/month)

This preserves the monthly quota for genuinely Google-necessary queries.

```python
r = requests.post(URL, json={
    'contents': [{'parts': [{'text': 'your query'}]}],
    'tools': [{'google_search': {}}]  # This enables grounding
})
# Check groundingMetadata.groundingChunks for web sources used
```

**DDGS (Free Web Search):**
```python
from ddgs import DDGS
results = DDGS().text('query', max_results=5)  
# Feed results as context to Gemini — no API key, no quota
```

**Key facts:**
- 5,000 free searches/month for grounding, shared across all models. $14/1K after.
- DDGS provides unlimited free alternative — use it first.
- Full architecture: `references/gemini-3-tier-architecture.md`
- DDGS details: `references/ddgs-free-search.md`

### Quota Tracking (Gemini Grounding)

Built monitoring system with PG tables + Python CLI + cron:

```bash
python3 ~/scripts/gemini_quota.py check          # Full status
python3 ~/scripts/gemini_quota.py can-i-search   # Yes/no
python3 ~/scripts/gemini_quota.py log --model X --label Y --searches N
```

Tables: `public.gemini_grounding_usage` (per-request), `public.gemini_quota_state` (monthly counter with auto-reset). Cron job `gemini-quota-monitor` checks every 6h, alerts at 80/90/95%.

### Context Persistence
```python
# Load once, reference many times
MASTER_CONTEXT = {
    "codebase": load_codebase(),
    "architecture": load_arch_docs(),
    "current_sprint": load_sprint_data(),
}

# Each request: "Given MASTER_CONTEXT, answer: [specific question]"
```

### Response Caching
```python
CACHE_TTL = {
    "architecture_decisions": "7 days",
    "daily_plan": "24 hours",
    "risk_assessment": "48 hours",
    "market_intel": "7 days",
}
```

## Routing Strategy (Production)

```python
ROUTING = {
    # GEMINI FREE — Strategic, long-context, grounded
    "daily_planning": "gemini_flash_free",
    "architecture_docs": "gemini_flash_free", 
    "log_analysis": "gemini_flash_free",
    "meeting_analysis": "gemini_flash_free",
    "grounded_research": "gemini_flash_free",
    
    # GROQ FREE — High-frequency coding/automation
    "vibe_coding": "groq_llama_33_70b",
    "automation_loops": "groq_llama_33_70b",
    "parallel_agents": "groq_llama_33_70b",
    
    # SONIC — Base model (DeepSeek V4 Pro removed 2026-12-05)
    "crm_logic": "sonic_qwen_a3b",
    "api_integrations": "sonic_qwen_a3b",
    "batch_processing": "sonic_qwen_a3b",
    
    # LOCAL — Privacy + reasoning
    "private_code": "local_r1_32b",
    "algorithm_design": "local_r1_32b",
}
```

## Verification Checklist

Before declaring an integration "ready":

- [ ] API key loads from `.env` correctly
- [ ] Package imports in venv (not system python)
- [ ] Model list returns expected models
- [ ] Minimal generation works (no 404/429)
- [ ] Rate limiter enforces RPM/RPD
- [ ] Error handling for 429/404/500
- [ ] Response caching works
- [ ] Batch requests work
- [ ] Cost tracking implemented
- [ ] Fallback chain tested

## References

- `references/free-tier-reality-aug2026.md` — Corrected free-tier reality: Gemini 20 req/day (not RPM), Groq free-model changes, GMI Cloud prepaid $50 top-up gate
- `references/gemini-free-tier-limits.md` — Current free tier limits
- `references/gemini-current-state.md` — Current Gemini state (models, keys, rate limits)
- `references/gemini-rate-limit-testing.md` — Rate limit testing methodology and results (Aug 2026)
- `references/gemini-model-quality-comparison.md` — Quality comparison across Flash models (logic, creative, code, reasoning)
- `references/gemini-grounding-testing.md` — Google Search grounding availability and quota tracking
- `references/ddgs-free-search.md` — DDGS: free, unlimited web search backend (no API key)
- `references/gemini-3-tier-architecture.md` — Vera ecosystem gateway: Bare → DDGS → Grounding
- `references/gemini-model-names.md` — Model name mapping (old → new)
- `references/rate-limiter.py` — Production rate limiter
- `references/gemini-sdk-migration.md` — generativeai → genai migration
- `templates/rate_limiter.py` — Starter rate limiter
- `scripts/validate_gemini.py` — Validation script