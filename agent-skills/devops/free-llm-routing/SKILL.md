---
name: free-llm-routing
description: Free LLM router — auto-fallback, no-key for AI agents.
category: devops
tags: [llm, routing, free, ai-agents, inference, fallback, kilo, groq, google, openrouter]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Free LLM Routing for AI Agents

> ⛔ **OLLAMA REMOVED — SEP 10, 2026 (Brian directive).** Local ollama is out of all workflows. Do NOT route to `ollama/qwen2.5:7b` or `localhost:11434`; do NOT inject ollama into configs. Free routing is KiloCode free models only. Text below referencing Ollama is STALE and superseded.

**Trigger:** Use when AI agents need free LLM inference across multiple providers with automatic fallback, capability-based selection, and no-API-key-required operation where possible.

**Authority:** Altair (VP Infrastructure) — Free LLM routing for the agent fleet.

---

## Overview

This skill provides a unified, production-ready router for free LLM inference across 7 providers (28 models total). Designed for AI agents and automation scripts that need reliable, free LLM access with automatic fallback and intelligent model selection.

**Key Features:**
- **11 models with zero API keys required** (via Kilo gateway) — **LOCAL ONLY** (K11-Alpha network)
- **28 total free models** across 7 providers
- **Automatic fallback chains** per model
- **Intelligent auto-selection** by capability, context window, and key preference
- **Sync + async interfaces** for agents and scripts
- **Provider-agnostic OpenAI-compatible API**

---

## Architecture

### Providers & Models (28 Total Free Models)\n\n| Provider | Models | Key Required | Local Only | Best For |\n|----------|--------|--------------|------------|----------|\n| **Kilo** (https://kilo.ai/api/gateway) | 11 | ❌ No | ✅ **Yes (K11-Alpha)** | General, coding, reasoning, 1M context |\n| **OpenRouter** | 4 | ✅ Yes | No | Model variety, DeepSeek R1 |\n| **Groq** | 4 | ✅ Yes | No | Ultra-fast inference (500-1000 tok/s) |\n| **Google AI** | 3 | ✅ Yes | No | Massive context (1-2M tokens) |\n| **Cloudflare** | 3 | ✅ Yes | No | Edge inference, 10M context |\n| **Google Antigravity** | 1 | ✅ Yes | No | Google's lightweight model |\n\n### Groq Free Model Verification (Sep 2026)\n- **Free-model IDs** recognised by the router: `groq/llama-3.3-70b-versatile` and `groq/mixtral-8x7b`.\n- **Key requirement**: Both models require a valid `GROQ_API_KEY`. The session's stored key was truncated/invalid, causing all live API calls (`curl https://api.groq.com/openai/v1/models`) to return `{"error":{"message":"Invalid API Key"}}`.\n- **Free-tier limits**: Policy-level 30 RPM, 14,400 RPD (Llama 3.3 70B). These are not verifiable without a working key and staying within caps.\n- **Free listing vs actual availability**: The router lists models as "free," but real serving depends on key validity and rate-limit compliance. A listed model ID does not guarantee a successful completion request without a valid key and compliant request rate.\n- **Fallback chain**: `groq/llama-3.3-70b-versatile` appears in fallback chains (e.g., primary `kilo-auto/free` → `groq/llama-3.3-70b-versatile` → `gemini-2.5-flash`). If the Groq key is missing or exhausted, those fallthroughs will also fail — ensure a different zero-key provider exists in the chain if Groq must be bypassed.\n

### Zero-Key Models (11 via Kilo Gateway) — **LOCAL ONLY**

| Model | Context | Capabilities |
|-------|---------|--------------|
| `kilo-auto/free` | 32K | Auto-routing |
| `nvidia/nemotron-3-ultra:free` | **1M** | Reasoning, long context |
| `nvidia/nemotron-3-super:free` | 128K | Reasoning |
| `inclusionai/ling-3.0-flash:free` | 32K | Agentic |
| `poolside/laguna-s-2.1:free` | 32K | Coding |
| `poolside/laguna-xs-2.1:free` | 32K | Lightweight coding |
| `tencent/hy3:free` | 32K | Agentic |
| `inclusionai/ling-2.6-1t:free` | 32K | Thinking/reasoning |
| `inclusionai/ling-2.6-flash:free` | 32K | Fast |
| `google/gemma-4-26b-a4b:free` | 32K | General |
| `stepfun/step-3.7-flash:free` | 32K | Fast |

**⚠️ CRITICAL: All 11 Kilo zero-key models ONLY work from the K11-Alpha local network** where `https://kilo.ai/api/gateway` resolves. They will NOT work from remote servers, CI/CD, or external machines.

**⚠️ NO OLLAMA** — Brian directive Sep 10, 2026. Local Ollama removed from all workflows. Do NOT route to `ollama/qwen2.5:7b` or `localhost:11434`. Free routing is KiloCode free models only.

---

## Core Components

### 1. FreeLLMRouter (Async)
Main router class with full async support:
```python
async with FreeLLMRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")
    review = await router.code_review(code)
```

### 2. SyncRouter (Sync Wrapper)
For non-async scripts:
```python
with SyncRouter() as router:
    response = router.quick_chat("Write a Python function")
    review = router.code_review(code)
```

### 3. Model Selection Logic
Auto-selects best model based on:
- **Capability** (chat, code, reasoning, agentic, long_context)
- **Key preference** (prefer_no_key=True by default)
- **Context window needed** (context_needed parameter)
- **Priority order** (auto_priority list)

---

## Fallback Chains

Automatic failover when primary model fails:

| Primary | Fallback Chain |
|---------|----------------|
| `kilo-auto/free` | `openrouter/free` → `groq/llama-3.3-70b-versatile` → `gemini-2.5-flash` |
| `nvidia/nemotron-3-ultra:free` | `gemini-2.5-flash` → `openrouter/free` |
| `groq/llama-3.3-70b-versatile` | `kilo-auto/free` → `openrouter/free` → `gemini-2.5-flash` |
| `gemini-2.5-flash` | `groq/llama-3.3-70b-versatile` → `kilo-auto/free` |

**Note: NO Ollama** — removed Sep 10, 2026 (Brian directive). All chains use cloud/remote free models only.

---

## Kilo Code CLI + SBOS Integration (Sep 2026)

### Kilo ACP Server Mode
Persistent agent delegation via `kilo acp --port 7332`:
- **Lifecycle**: Altair manages — starts on-demand via SSH, keeps running, restarts via systemctl if needed
- **Discovery**: Kilo writes ACP URL to `public.graph_nodes.metadata` → Altair reads dynamically
- **Auth**: Tailscale mesh + mTLS (self-signed CA, Ansible-managed, 90-day cron rotation)
- **SBOS Context Injection**: `generate_kilo_context.py` injects initiative/goals/graph/second_brain/HWQ at session start
- **Node Affinity**: Project-level routing (contactflowcrm → X79-1, SBOS core → Echo, etc.) — deferred until scaling patterns emerge
- **Training Path**: See `references/training-goal.md` — Week 4 (Kilo CLI), Week 7 (ACP/JSON-RPC), Weeks 9-10 (Ansible/systemd)

### Kilo Gateway Free Models (19 verified Sep 20 2026)

Always re-derive from `kilo models | grep ':free$' | sort` — the live count changes without notice. As of Sep 20, 19 `:free` models are available via the Kilo Gateway. Excluded from this list (NOT Kilo Gateway models): `deepseek/deepseek-v4-flash-0731:free` (DeepSeek provider), `openrouter/free` (OpenRouter router). The cached `fallback_models.json` contains 20 entries including these two non-Kilo entries — do not use it as the canonical Kilo free list.
```
kilo/cohere/north-mini-code:free
kilo/dots-studio/dots-3-note-preview:free
kilo/inclusionai/ling-3.0-flash-fin:free
kilo/inclusionai/ling-3.0-flash-sante:free
kilo/inclusionai/ling-3.0-flash-vl:free
kilo/liquid/lfm-2.5-2.6b:free
kilo/nex-agi/nex-n2.5-mini:free
kilo/nex-agi/nex-n2.5-pro:free
kilo/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
kilo/nvidia/nemotron-3-super-120b-a12b:free
kilo/nvidia/nemotron-3-ultra-550b-a55b:free
kilo/nvidia/nemotron-3.5-content-safety:free
kilo/nvidia/nemotron-3.5-lightning:free
kilo/poolside/laguna-s-2.1:free
kilo/poolside/laguna-xs-2.1:free
kilo/stepfun/step-3.7-flash:free
kilo/thinkingmachines/inkling-small:free
kilo/z-ai/glm-5.2:free
```

### Knowledge Write-Back Patterns for Kilo Workers
```python
# Agent dreams
INSERT INTO altair.agent_dreams (agent_name, summary, learnings, decisions, tags, created_at)
VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())

# Knowledge bridge (fleet broadcast)
INSERT INTO altair.knowledge_bridge (sender, target, subject, message, urgency, created_at)
VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())

# Second brain (verified learnings)
INSERT INTO altair.second_brain (topic, content, category, tags, confidence, verification_status, created_at)
VALUES (%s, %s, %s, %s, %s, 'agent_consensus', NOW())

# HWQ completion
UPDATE successbrian_os.high_volume_work_queue
SET status=%s, result_data=%s, completed_at=NOW() WHERE id=%s

# AnythingLLM push
POST http://localhost:3001/api/v1/workspace/{slug}/documents
```

### Worker Registration
```sql
INSERT INTO public.delegation_worker_types (name, description, capabilities, model_preference, max_concurrent, created_at)
VALUES ('kilo-vibe-coder', 'Kilo Code CLI for v11 projects',
  '["code","refactor","test","scaffold","review","architecture","migrate","debug"]',
  'kilo-auto/balanced', 3, NOW())
ON CONFLICT (name) DO UPDATE SET capabilities=EXCLUDED.capabilities;
```

### Graph Topology
```sql
INSERT INTO public.graph_nodes (label, node_type, description, metadata, created_at)
VALUES ('Kilo Vibe Coder', 'worker', 'Kilo Code CLI headless agent',
  '{"worker_type":"kilo-vibe-coder","transport":"acp","port":7332,"acp_url":"http://kilo-acp.alpha.sbos:7332"}', NOW());

-- Edges: Operations(2) → Kilo → N8N Automations(16) → DealsDesk Vision Grader(65)
```

### For Scripts (Sync)
```python
from free_llm_router import SyncRouter

with SyncRouter() as router:
    response = router.quick_chat("Write a Python function")
    review = router.code_review(code)
```

### Direct Kilocode Integration Pattern (Aug 28, 2026)
For direct HTTP API access (when you don't want to use the router classes):

```python
import os
import requests

KILCODE_API_URL = "https://api.kilo.ai/api/gateway/chat/completions"
KILCODE_API_KEY = os.environ.get("KILOCODE_API_KEY")

def kilocode_completion(model, prompt, **kwargs):
    """OpenAI-compatible completion call to Kilocode"""
    messages = [{"role": "user", "content": prompt}] if isinstance(prompt, str) else [{"role": "user", "content": str(prompt)}]
    
    response = requests.post(
        KILCODE_API_URL,
        headers={
            "Authorization": f"Bearer {KILCODE_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": messages,
            "stream": False,
            "max_tokens": kwargs.get("max_tokens", 4000),
            "temperature": kwargs.get("temperature", 0.1),
            **( {"options": kwargs["options"]} if "options" in kwargs else {})
        },
        timeout=kwargs.get("timeout", 900)
    )
    
    if response.status_code != 200:
        raise Exception(f"Kilocode API error: {response.status_code} - {response.text}")
    
    result = response.json()
    return result.get("choices", [{}])[0].get("message", {}).get("content", "")

# Example usage:
# result = kilocode_completion("nvidia/nemotron-3-super-120b-a12b:free", "Extract names from: John Smith and Jane Doe work at Acme Corp.")
```

**Key points for direct integration:**
- Kilocode uses OpenAI-compatible `/chat/completions` endpoint (not Ollama's `/api/generate`)
- Convert simple prompts to `messages=[{"role": "user", "content": prompt}]` format
- Response parsing: `result["choices"][0]["message"]["content"]`
- Always check `status_code == 200` before parsing response
- Set appropriate `max_tokens` and `temperature` for your use case
- Handle API errors gracefully with retry logic if needed

### Qwen 3.6 Task Processing Pattern (Aug 29, 2026)
For lead enrichment pipelines using Qwen 3.6 tasks (based on Altair's production findings):

```python
# Primary extraction model for Qwen 3.6 tasks
# Best for: Person name, company, location extraction from short lead texts
primary_model = "poolside/laguna-s-2.1:free"  # 262k ctx, 32k max - excellent for entity extraction

# Post-processing/correction model for Qwen 2.5 tasks  
# Best for: JSON cleanup, false positive extraction, light reasoning
postprocess_model = "thinkingmachines/inkling-small:free"  # 1M ctx, 262k max - verified working

# MODELS TO AVOID FOR HIGH-VOLUME PROCESSING:
# thinkingmachines/inkling:free - Rate limited to ~500 requests/day (429 errors after limit)

# Verified prompt template for lead enrichment:
def create_enrichment_prompt(lead_text):
    return f"""From the following lead text, extract the person name, company/organization, city, state, and any other relevant details (email, phone, title, etc.).
Return ONLY a JSON object with these fields (use empty string if not found):
{{
  "person_name": "",
  "company": "",
  "city": "",
  "state": "",
  "email": "",
  "phone": "",
  "title": "",
  "notes": ""
}}
Lead text: {lead_text}"""
```

**Performance Notes:**
- With working models: ~2-4 tasks/minute per daemon instance
- Rate-limited models: Effectively 0 tasks/minute after limit reached
- Backlog clearance: 100+ pending tasks cleared in hours (not days) when using non-rate-limited models

### Qwen 3.6 Task Processing Pattern (Aug 29, 2026)
For lead enrichment pipelines using Qwen 3.6 tasks (based on Altair's production findings):

```python
# Primary extraction model for Qwen 3.6 tasks
# Best for: Person name, company, location extraction from short lead texts
primary_model = "poolside/laguna-s-2.1:free"  # 262k ctx, 32k max - excellent for entity extraction

# Post-processing/correction model for Qwen 2.5 tasks  
# Best for: JSON cleanup, false positive extraction, light reasoning
postprocess_model = "thinkingmachines/inkling-small:free"  # 1M ctx, 262k max - verified working

# MODELS TO AVOID FOR HIGH-VOLUME PROCESSING:
# thinkingmachines/inkling:free - Rate limited to ~500 requests/day (429 errors after limit)

# Verified prompt template for lead enrichment:
def create_enrichment_prompt(lead_text):
    return f"""From the following lead text, extract the person name, company/organization, city, state, and any other relevant details (email, phone, title, etc.).
Return ONLY a JSON object with these fields (use empty string if not found):
{{
  "person_name": "",
  "company": "",
  "city": "",
  "state": "",
  "email": "",
  "phone": "",
  "title": "",
  "notes": ""
}}
Lead text: {lead_text}"""
```

**Performance Notes:**
- With working models: ~2-4 tasks/minute per daemon instance
- Rate-limited models: Effectively 0 tasks/minute after limit reached
- Backlog clearance: 100+ pending tasks cleared in hours (not days) when using non-rate-limited models

---

## b.ai (BiPi.ai) Provider — Sep 2026

**b.ai** (BiPi.ai) verified live Sep 14, 2026. API: `https://api.b.ai/v1` (OpenAI-compatible). Key: `sk-4e4nw63gmtbzu4yrdyx0epe0gqtuqwf8`. **47 models confirmed reachable** (HTTP 200 on `/v1/models`). Configured in `~/.hermes/config.yaml` as provider `b-ai` + fallback entry `b-ai/free` (#10 of 10).

**Pitfall:** Not all 47 models are free-tier. Individual model IDs must be tested for `content` (not `content:null`) and no 429 before routing production traffic. Zero paid APIs per Brian's standing rule. See `references/bai-api-verification-2026-09-14.md`.

## Environment Variables

| Provider | Env Var | Required For |
|----------|---------|--------------|
| Kilo | (none) | Zero-key models | **See also:** `references/kilo-free-models-2026-09-14.md` (live catalog, 17 :free models, retired/warning list) |
| b.ai | `BAI_API_KEY` | b.ai models | See `references/bai-api-verification-2026-09-14.md` — 47 models verified live Sep 14, key in config.yaml |
| OpenRouter | `OPENROUTER_API_KEY` | OpenRouter models |

---
| OpenRouter | `OPENROUTER_API_KEY` | OpenRouter models |
| Groq | `GROQ_API_KEY` | Groq models |
| Google AI | `GEMINI_API_KEY` | Gemini models |
| Cloudflare | `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` | Cloudflare models |
| Google Antigravity | `GOOGLE_ANTIGRAVITY_API_KEY` | Antigravity models |

---

**Presenting to Brian:** Lead with decisions, not implementation. Ask rather than decide. 3 options max, 1-2 sentences each. Plain language, no jargon.

## Files

| File | Purpose |
|------|---------|
| `free_llm_router.py` | Main router implementation (async + sync) |
| `kilo_ide_interface.py` | Kilo-specific IDE-style interface |
| `forensic_search_agent_v2.py` | Deep technical search agent |
| `forensic_search_tool_v2.py` | CrewAI tool wrapper |
| `references/organization-enrichment-pipeline.md` | Session‑specific detail on building an automated organization enrichment pipeline from Qwen 3.6 task outputs to enrich company data via SearXNG searches. |
| `references/hermes-tools-import-issue.md` | Document hermes_tools import prerequisite for `llm-failure-auto-fixer` script (2026-09-04) — updated with dual-script architecture and config drift protection pattern |
| `references/llm-failure-auto-fixer-model-section-gap.md` | LLM Failure Auto-Fixer — Model Section DeepSeek Drift (Sep 9, 2026): when inject_ollama_fallback_all_profiles() only patches fallback_providers, stale model.provider=deepseek/model.default=deepseek-v4-pro survives, triggering config.yaml deepseek checks. Fix: overwrite model.provider and model.default to kilocode/kilo-auto/free during injection. Verified across 44 profiles. |
| `references/cron-run-verification-2026-09-04.md` | Session detail: Sep 4 cron run detection commands, fleet-wide verification, run results, and script dual-architecture notes |
| `references/fixes_sep5_2026.md` | Fixes applied to LLM failure auto-fixer scripts during Sep 5 2026 session (balance parser, YAML dedup, Kilocode variable interpolation) |
| `references/llm-failure-auto-fixer-validation-2026-09-05.md` | Session detail: Validation of LLM failure auto-fixer during DeepSeek negative balance hard stop (−$0.35, is_available=false), including fleet-wide drift check across 24 profiles and confirmation of ecosystem resilience via fallback activation. |
| `references/deepseek-first-fallback-sep2026.md` | Common fleet fallback (DeepSeek → Groq → Kilo) implemented Sep 9 2026: the rewritten `free_fallback_refresh.py` chain builder, DeepSeek balance gate, MiniMax-free retirement, Groq model retirement + 403-1010 Cloudflare block, and the live non-Gemini Kilo free catalog. |
| `references/fallback-chain-deep-dive-2026-09-12.md` | Sep 12 2026 deep-dive: live probe of the 12-model chain (which models 429 / return content:null), the 479-enabled-cron-job bottleneck, the "DeepSeek funded but not used" staleness, fallback[0]==primary no-op, paid-auxiliary leak, and the 5-step verification recipe. |

---

## Qwen 3.6 Task Processing Pattern (Aug 29, 2026)
For lead enrichment pipelines using Qwen 3.6 tasks (based on Altair's production findings):

```python
# Primary extraction model for Qwen 3.6 tasks
# Best for: Person name, company, location extraction from short lead texts
primary_model = "poolside/laguna-s-2.1:free"  # 32k ctx - excellent for entity extraction from short lead texts

# Post-processing/correction model for Qwen 2.5 tasks 
# Best for: JSON cleanup, false positive extraction, light reasoning
postprocess_model = "thinkingmachines/inkling-small:free"  # Verified working for cleanup tasks

# MODELS TO AVOID FOR HIGH-VOLUME PROCESSING:
# thinkingmachines/inkling:free - Rate limited to ~500 requests/day (429 errors after limit)
# nvidia/nemotron-3-super-120b-a12b:free - Requires payment/auth despite :free tag

# Verified prompt template for lead enrichment:
def create_enrichment_prompt(lead_text):
    return f\"\"\"From the following lead text, extract the person name, company/organization, city, state, and any other relevant details (email, phone, title, etc.).
Return ONLY a JSON object with these fields (use empty string if not found):
{
  \"person_name\": \"\",
  \"company\": \"\",
  \"city\": \"\",
  \"state\": \"\",
  \"email\": \"\",
  \"phone\": \"\",
  \"title\": \"\",
  \"notes\": \"\"
}}
Lead text: {lead_text}\"\"\"

# Example usage in task processing loop:
# result = kilocode_completion(primary_model, create_enrichment_prompt(lead_notes))
# parsed = json.loads(result)  # Should yield structured lead data
```

**Performance Notes from Production (Aug 29, 2026):**
- With working models (poolside/laguna-s-2.1:free + thinkingmachines/inkling-small:free): ~2-4 tasks/minute per daemon instance
- Rate-limited/auth-failing models: Effectively 0 tasks/minute after limit reached or immediate errors
- Backlog clearance: Reduced pending qwen3.6_task from 108 to 70 in ~30 minutes of processing (10+ tasks/minute with 2 daemon instances)
- Successful extractions observed: person_name, company, city, state, title fields populated correctly
- Value-added notes field: Model provides helpful context when data is sparse (e.g., \"Only last name 'Harris' and state abbreviation 'GA' provided...\")

**Daemon Implementation Pattern:**
- Uses SKIP LOCKED for safe concurrent processing across multiple instances
- Separate fast/slow loops: qwen2.5_task every 5s, qwen3.6_task every 30s
- Post-processing: Qwen 2.5 model cleans Qwen 3.6 output + extracts false positive corrections
- Error handling: Graceful degradation with error capture in result_data

## Organization Enrichment Pipeline from Qwen 3.6 Output (Aug 29, 2026)
Building on successful Qwen 3.6 task processing, create an automated organization enrichment pipeline:

1. **Seed Generation** (run every 20-30 min via cron or daemon):
   ```sql
   WITH recent AS (
     SELECT
       (result_data->>'company') AS company,
       (result_data->>'city')    AS city,
       (result_data->>'state')   AS state
     FROM people.tasks
     WHERE task_type = 'qwen3.6_task'
       AND status = 'done'
       AND completed_at > NOW() - INTERVAL '4 hours'
       AND result_data IS NOT NULL
       AND result_data->>'company' IS NOT NULL
       AND TRIM(result_data->>'company') <> ''
   )
   SELECT DISTINCT company, city, state FROM recent;
   ```
   For each row, generate SearXNG queries:
   - `"company name"`
   - `"company name" site:linkedin.com`
   - `"company name" news`
   - `"company name" crunchbase`
   - `"company name" "about us"` or `"company name" contact`
   Insert into `searxng_search_queue` with `search_type='organization'`, priority=5, source_group='qwen36_org_seed'.

2. **Processing**: Existing `searxng_processor_daemon.py` handles `search_type='organization'` and writes to `people.organizations`.

3. **Organization Parser** (update/insert):
   From SearXNG results (title, snippet, URL, raw HTML):
   - name: exact match or page title
   - website: first result URL if looks like a domain
   - industry/description: from snippets or JSON-LD
   - city/state: from seed or re-extract
   - source: `'searxng_org_enrich'`
   - lead_score: base + boost for website, LinkedIn, etc.
   - tags: e.g. `['real_estate','florida','linkedin_found']`
   - primary_email/phone: Vera-style extractors on fetched pages
   - extra_data (JSONB): store:
     * `linkedin_url`
     * `news_articles` (list of {title,url,date})
     * `crunchbase_url`
     * `employee_count_estimate`
     * `stock_ticker`, `exchange`
     * `revenue_estimate`

4. **Linking People to Organizations**:
   - Add `organization_id` to `people.person_tags` (tag format `org:<org_id>`) OR
   - Store `organization_ids` array in `people.extra_data`.

5. **Follow‑up Enrichment**: After organization rows exist, seed additional searches:
   - Employee LinkedIn: `"company name" site:linkedin.com/in/`
   - Recent news: `"company name" news after:YYYY-MM-DD`
   - Social media (Facebook, Twitter)
   - SEC filings if public
   - Employee count estimators (Zoominfo, Bloomberg)

**Verification**:
- Monitor `searxng_search_queue` for organization seeds.
- Check `searxng_processor_daemon.py` logs.
- Query `people.organizations` for website, industry, extra_data.
- Validate links via `person_tags` or extra_data.
- Target throughput: 10‑20 org enrichments/hr depending on volume.

**Notes**:
- Reuses existing SearXNG infrastructure and Kilocode models.
- No new external API costs.
- Builds a self‑reinforcing lead enrichment graph.

## Organization Enrichment Pipeline from Qwen 3.6 Output (Aug 29, 2026)
Building on successful Qwen 3.6 task processing, create an automated organization enrichment pipeline:

1. **Seed Generation** (run every 20-30 min via cron or daemon):
   ```sql
   WITH recent AS (
     SELECT
       (result_data->>'company') AS company,
       (result_data->>'city')    AS city,
       (result_data->>'state')   AS state
     FROM people.tasks
     WHERE task_type = 'qwen3.6_task'
       AND status = 'done'
       AND completed_at > NOW() - INTERVAL '4 hours'
       AND result_data IS NOT NULL
       AND result_data->>'company' IS NOT NULL
       AND TRIM(result_data->>'company') <> ''
   )
   SELECT DISTINCT company, city, state FROM recent;
   ```
   For each row, generate SearXNG queries:
   - `"company name"`
   - `"company name" site:linkedin.com`
   - `"company name" news`
   - `"company name" crunchbase`
   - `"company name" "about us"` or `"company name" contact`
   Insert into `searxng_search_queue` with `search_type='organization'`, priority=5, source_group='qwen36_org_seed'.

2. **Processing**: Existing `searxng_processor_daemon.py` handles `search_type='organization'` and writes to `people.organizations`.

3. **Organization Parser** (update/insert):
   From SearXNG results (title, snippet, URL, raw HTML):
   - name: exact match or page title
   - website: first result URL if looks like a domain
   - industry/description: from snippets or JSON-LD
   - city/state: from seed or re-extract
   - source: `'searxng_org_enrich'`
   - lead_score: base + boost for website, LinkedIn, etc.
   - tags: e.g. `['real_estate','florida','linkedin_found']`
   - primary_email/phone: Vera-style extractors on fetched pages
   - extra_data (JSONB): store:
     * `linkedin_url`
     * `news_articles` (list of {title,url,date})
     * `crunchbase_url`
     * `employee_count_estimate`
     * `stock_ticker`, `exchange`
     * `revenue_estimate`

4. **Linking People to Organizations**:
   - Add `organization_id` to `people.person_tags` (tag format `org:<org_id>`) OR
   - Store `organization_ids` array in `people.extra_data`.

5. **Follow‑up Enrichment**: After organization rows exist, seed additional searches:
   - Employee LinkedIn: `"company name" site:linkedin.com/in/`
   - Recent news: `"company name" news after:YYYY-MM-DD`
   - Social media (Facebook, Twitter)
   - SEC filings if public
   - Employee count estimators (Zoominfo, Bloomberg)

**Verification**:
- Monitor `searxng_search_queue` for organization seeds.
- Check `searxng_processor_daemon.py` logs.
- Query `people.organizations` for website, industry, extra_data.
- Validate links via `person_tags` or extra_data.
- Target throughput: 10‑20 org enrichments/hr depending on volume.

**Notes**:
- Reuses existing SearXNG infrastructure and Kilocode models.
- No new external API costs.
- Builds a self‑reinforcing lead enrichment graph.

---

## Pitfalls & Gotchas

0. **⚠️ Kilo gateway URL CHANGED (Sep 2026):** the working URL is
   `https://kilo.ai/api/gateway` (OpenAI-compatible, no key). The old
   `https://api.kilo.ai/api/gateway` and `https://gateway.kilocode.ai/v1` are
   DEAD (return 404/503). Update any hardcoded `gateway.kilocode.ai` or
   `api.kilo.ai` base_url to `kilo.ai/api/gateway`. Verified live:
   `kilo-auto/free` auto-routes to a free model via this URL. The OpenRouter
   API key in .env is a placeholder, so   OpenRouter-keyed fallbacks are broken — use the kilocode (kilo.ai) path.
   Discovery → fallback is wired via `/home/successbrian/scripts/free_fallback_refresh.py`
   (see `free-model-offer-intel` skill).
   NOTE (2026-09-09): `minimax/minimax-m3:free` and `minimax/minimax-m2.7:free`
   are RETIRED — absent from the live catalog (HTTP 404 on chat); only their
   non-free base IDs remain. Do not reference them in any fallback chain.
1. **Rewriting config.yaml fallback blocks programmatically:** a regex like
   `^fallback_model:.*?(?=^[a-z_]+:)` stops at the FIRST adjacent top-level key
   (`fallback_providers`), leaving a duplicate key that silently overrides
   (YAML last-key-wins — `hermes fallback list` still shows the OLD chain even
   though the new block was written). Use index-based slicing over top-level key
   positions instead (see `free_fallback_refresh.py` `main()`), then verify with
   `yaml.safe_load` (assert the key appears exactly once) AND `hermes fallback list`.
2. **Groq models require API key** — Won't appear in no-key lists
2. **Google AI Studio logs prompts** — Avoid sensitive data
3. **Nemotron models log prompts** — NVIDIA logs all prompts
3. **Cloudflare needs account_id** — Set `CLOUDFLARE_ACCOUNT_ID`
4. **Rate limits apply** — Free tiers have limits (Groq: 30 req/min, Google: 15 req/min)
5. **Nemotron 3 Ultra = 1M context** — Best for large repo analysis
6. **Fallback chains skip key-required models** when no key available
7. **Auto-priority prefers no-key models** — Kilo models rank highest without keys
8. **⚠️ Broken fallback chain anti-pattern (Aug 30, 2026):** If all `fallback_providers` entries in a profile's `config.yaml` use the SAME `provider` name (e.g. all `provider: kilocode` with different `model` values), a missing or empty `api_key` for that provider causes ALL fallbacks to fail identically — there is no actual fallback. Vera's working chain works because Vera has a valid kilocode API key; arbitrage-scout's fails because its `model.api_key: ''` is empty and every fallback entry also uses `provider: kilocode`. Fix: either set the env var for that provider, or ensure the fallback chain includes a DIFFERENT provider (e.g. kilocode → openrouter → groq) that can accept the same zero-key or differently-keyed models. See `cron-monitoring-reference/references/ecosystem-analysis-2026-08-30-0124.md` for the full diagnosis.\n\n9. **Groq API key verification (Sep 2026):** The router lists `groq/llama-3.3-70b-versatile` and `groq/mixtral-8x7b` as free models, but both require a valid `GROQ_API_KEY`. A truncated/invalid key causes `invalid_api_key`; but on K11-Alpha (Sep 2026) the key is VALID and the real failure is `HTTP 403 error code: 1010` (Cloudflare IP ban on `/v1/chat/completions` only — `/v1/models` still returns 200). Do NOT rotate the key for a 403-1010. When Groq is the only fallback provider and its key is exhausted/unavailable, the entire fallback chain stalls. Always include a zero-key provider (e.g., kilocode `kilo-auto/free`) as a backup in the fallback chain.\n",

### 8a. **free_fallback_refresh.py — CENTRALIZED self-updating catalog (Sep 2026)**

The fleet no longer hardcodes free-model IDs. `free_fallback_refresh.py` is the
single WRITER; `llm_fallback.py` is the single READER that scripts import
instead of hardcoding model strings.

**Cadence: TWO layers (corrected Sep 12, 2026).** The free-catalog *health
probe* (deep live PING + best-first re-rank) is expensive and stays DAILY:
`7 4 * * *` runs `free_fallback_refresh.py --health`. BUT a lightweight
no-`--health` pass (`*/30 * * * *`) refreshes the free catalog. **RETIRED (2026-12-05): the DeepSeek-balance gate and the funded-DeepSeek → primary rule are gone — Brian's 2026-09-12 standing rule is superseded by his 2026-12-05 ruling removing the DeepSeek cloud lane. Sonic is the base model; nothing flips the fleet primary to DeepSeek.** The no-`--health` run just fetches the Kilo catalog + ranks by context window — cheap and idempotent (re-run = noop).

- Fetches the LIVE Kilo catalog (`https://kilo.ai/api/gateway/models`), NOT
  OpenRouter (the old OpenRouter-fetch + `PREFERRED_ORDER` + cached
  `fallback_models.json` path is retired).
- Filters to free text models (excludes audio/video/safety/Gemini/MiniMax).
- Writes the canonical catalog `~/.hermes/shared/llm_fallback_catalog.json`
  (read by `llm_fallback.py`: `get_catalog()` / `get_fallback_chain()` /
  `best_kilo_model()`).
- Also refreshes the model-selector's compat file
  `/home/agents/workspace/config/kilocode-gateway.json` (so the KiloCode
  model-selector tool doesn't go stale either).
- Rewrites every profile's `model` primary + `fallback_providers` idempotently
  (timestamped backup + YAML validation).

The `--health` pass PING-probes each free model and re-ranks best-first by live
responsiveness (ok > reasoning_only > rate_limited > dead). Free models change
WITHOUT notice — this daily self-heal is what keeps the chain current. The two
old redundant `kilocode-model-sync.py` crons (5am + 6h) are paused; the
refresher supersedes them.

### Provider-failure recovery order

When a provider failure or transition is detected, refresh the canonical chain
before running the narrower auto-fixer:

```bash
python3 /home/successbrian/scripts/free_fallback_refresh.py --health
python3 /home/successbrian/scripts/llm_failure_auto_fixer.py
```

The health refresh is the discovery and configuration step: it probes Groq completion reachability, fetches and probes the live
Kilo free-text catalog, writes `~/.hermes/shared/llm_fallback_catalog.json`, and
rewrites every profile's `model` and `fallback_providers` sections idempotently.
The auto-fixer is the resilience step: it ensures Ollama `qwen2.5:7b` is
Priority #1, removes dead profile-local DeepSeek credentials (the lane is
removed — the credentials are always dead), scans cron drift, restarts the cron ticker, and runs the seven-check
verification protocol.

Do not treat the hardcoded OpenRouter/Nemotron list in
`llm_failure_auto_fixer.py`'s `FALLBACK_CHAIN` as the operational chain. It is a
bootstrap fallback only. The shared catalog and the live `--health` output are
authoritative. Use `--health` for a failure/transition run or the daily
scheduled run, not on every heartbeat.

After both commands, require all of the following before reporting success:

1. The refresher reports `error=0`.
2. The auto-fixer reports `RESULT: SUCCESS`.
3. `hermes --profile altair fallback` shows the live primary plus an Ollama-first
   fallback chain.
4. The shared catalog exists and has a non-empty `fallback_chain`.
5. The cron scan reports its real `total_checked`; never accept a hardcoded zero.
6. Both monitor scripts exit 0.

**Current result (Sep 10, 2026):** the health refresh found 18 free text models,
DeepSeek remained available at approximately $36.6, Groq completions remained
Cloudflare-blocked, and the deployed chain was Ollama first followed by 12 live
Kilo routes. The auto-fixer then checked 597 cron jobs with 0 drift and all seven
verification checks passed.

**Related:** `free-model-offer-intel` skill monitors for new free-model offers via\nOpenRouter API integration.\n\n10. **Fallback Chain May Be Configured But Not Processing**: After LLM failure detection and fallback activation, verify that the new model is actually processing tasks. A fallback chain can be correctly configured in config.yaml but still result in stalled pipelines if:\n   - The fallback model is rate-limited or unavailable\n   - Service restarts didn't complete properly\n   - There are downstream issues unrelated to LLM providers\n   
   Fix: After any LLM fallback event, check:\n   - Actual task processing rates (not just service status)\n   - Logs for successful completion of tasks with the fallback model\n   - Pipeline counter movement indicating recovery\n   - Worker-specific productivity metrics

11. **Config drift protection blocks stale cron jobs (Sep 2026)**: When `config.yaml` changes (e.g., DeepSeek → kilocode), Hermes auto-migrates cron jobs but blocks unpinned ones with `RuntimeError: Skipped to prevent unintended spend`. In `cron/jobs.json`, `provider_snapshot`/`model_snapshot` are historical metadata — check the active `provider`/`model` fields instead. If `provider == "kilocode"` but `provider_snapshot == "deepseek"`, the job is safely migrated. Only flag if the active `provider` is still `"deepseek"`. Prevents unintended spend during provider transitions. See `references/hermes-tools-import-issue.md`.

12. **⚠️ stepfun/step-3.7-flash:free returns 503 (Sep 2026)**: The `deepseek_balance_check.json` shows this model returning HTTP 503 (service temporarily unavailable). Remove from active fallback chains until it stabilizes.

13. **⚠️ Throughput drop on LLM-dependent pipelines after DeepSeek migration (Sep 5, 2026)**: Free KiloCode models process ~50-100 tasks/hour for LLM-dependent extraction (holehe_enrich, qwen3.6_task) vs DeepSeek's ~500/hour (~85-90% drop). The fallback chain works but at lower throughput. MSV scrapers (non-LLM) saw ~58% drop due to Cloudflare, not provider. See deepseek-standing-order skill's `references/deepseek-migration-timeline-sep2026.md` for full throughput analysis.

14. **Verify chain is LIVE, not just configured**: After any fallback activation, check actual task processing rates, not just service status. Post-migration: 7,721 qwen3.6_task tasks with 0 completions after Sep 5 14:08 despite all services appearing healthy — the fallback model was too slow for the extraction workload.

15. **⚠️ Deprecated API URL and Missing Keys (Sep 2026 audit)**:
- **Deprecated `api.kilo.ai` URL**: The `oliabo-edina` profile's `custom_providers` section used `base_url: https://api.kilo.ai/api/gateway/` which is DEAD (returns 404/503). The working URL is `https://kilo.ai/api/gateway`. Verified live: `kilo-auto/free` returns "OK" (cost $0, provider GMICloud). Always update any hardcoded `api.kilo.ai` references to `kilo.ai` when migrating models.

16. **Cron jobs bypass the profile primary (Sep 2026)**: rewriting `config.yaml`
   `model`/`fallback_providers` does NOT change cron jobs that carry their OWN
   `provider`/`model` fields. Audit found 594/594 cron jobs hardcoded
   `provider: kilocode` — zero inherited the profile config. To actually route
   cron jobs through the shared chain you must either strip the per-job
   `provider`/`model` override or rewrite each job's fields; a config-level
   `fallback_providers` edit alone only affects interactive/gateway sessions and
   un-overridden jobs. Verify with a sweep over `*/cron/jobs.json`, not just the
   profile configs.

16c. **"Script passed" is NOT "chain works" — live-probe before claiming done
   (Sep 12, 2026)**: A generated chain + passing YAML validation says nothing
   about whether the fleet actually routes correctly. Before reporting a
   fallback fix as done, run the verification recipe in
   `references/fallback-chain-deep-dive-2026-09-12.md`: (1) live-completion
   probe every model (reject `content:null` and 429), (2) count ENABLED
   non-paused cron jobs carrying their OWN `model:` override — not just
   config.yaml, (3) assert `fallback[0] != primary` (else first hop is a no-op
   duplicate that logs `Fallback skip: ... resolves to the same backend`),
   (4) check the paid-auxiliary lane, (5) check DeepSeek balance live before
   trusting a stale catalog `available:false`.

16d. **Reasoning-only `:free` models return `content: null` (Sep 12, 2026)**:
   `inclusionai/ling-3.0-flash-vl/sante/fin:free` dump text into
   `message.reasoning` and leave `message.content = null`. An agent fallback
   reads `content`, so these are BROKEN as fallbacks. `probe_kilo()` already
   labels them `reasoning_only` but `build_fallback_entries()` still INCLUDES
   them — filter `reasoning_only` and `rate_limited` OUT of the chain, not just
   report them.

16e. **Paid auxiliary lane leaks spend (Sep 12, 2026)**: recurring log warning
   `PAID lane engaged ... 'google/gemini-3.6-flash' is not a :free SKU and may
   incur real spend`. Violates free-only + non-Gemini rules. Fix:
   `auxiliary.free_only: true` fleet-wide (and/or
   `auxiliary.openrouter_model` to a `:free` model).

16b. **Single-model bottleneck (Sep 12, 2026)**: When all `fallback_providers`
   entries use the SAME provider with DIFFERENT models, gateway quota can still
   concentrate on one route. The fleet fix distributes Kilo free models across
   12 concrete `:free` routes while keeping `kilo-auto/free` first per the
   standing order. Do not collapse the chain back to one model. Verify by
   counting unique `(provider, model)` pairs across profile configs and the
   shared catalog; require more than one unique Kilo model. See
   `references/fallback-chain-distribution-sep2026.md` for the architecture.

17. **A scout/monitor that writes to knowledge_bridge is NOT notifying the user
   (Sep 2026)**: `free_model_scout.py` "pushes" high-severity findings to
   `public.knowledge_bridge (target 'all')`, but that is a DATABASE TABLE, not a
   channel — nothing reads it and forwards to Brian. 26 real free-route
   detections sat silently in the DB. Always verify the END of the delivery
   chain (DB insert → a reader → an actual message channel like Telegram/SBOS
   outbox) before claiming a monitor "works". Companion noise bug: the scout's
   Hugging Face feed logs every hobbyist weight upload as an offer (8,457 of
   8,483 rows were `new_model` noise, 26 were real `free_model`) — filter it
   hard or demote to a silent log.
- **Groq API key in .env**: The canonical fallback chain includes the `groq` provider; `GROQ_API_KEY` must be set in `~/.hermes/.env` for that fallback to function; otherwise the chain silently fails over to the next model. (DeepSeek was removed from the chain 2026-12-05; DEEPSEEK_API_KEY is retired.) Only `KILOCODE_API_KEY` is currently configured in the active `.env` profiles.
- **Cron drift pattern**: 70+ `jobs.json.backup*` files in `/home/successbrian/.hermes/profiles/altair/cron/` document prior minimax/DeepSeek migration drift. The `free_fallback_refresh.py` script (`/home/successbrian/scripts/free_fallback_refresh.py`) performs fleet-wide refresh every 30 min via cron (`2,32 * * * *`). After any global model change, re-run this script to update all profile `fallback_providers` blocks and validate YAML.

18. **HuggingFace popularity signals for rising/definite-star model discovery
    (Sep 2026)**: Brian does NOT want every new free model — he wants the ones
    becoming "rising stars" or "definite stars," especially smart/fast models he
    can run locally. HF exposes this on the no-auth models search API:
    `likes` = star count (definite stars), `trendingScore` = recency-weighted
    rising-star score, and `GET /api/trending` → `{"recentlyTrending":[...]}` with
    `repoData.{id,likes,downloads,pipeline_tag,numParameters,tags}`. Filter with
    `pipeline_tag=text-generation&sort=trendingScore&direction=-1` (rising) or
    `sort=likes` (definite), then filter by param-size tags (`edge-ai`,
    `on-device`, `moe`, `fp8`, or `numParameters`) to what the rigs can host.
    Do NOT feed the raw "newest upload" stream anywhere user-facing — it's 99%
    hobbyist weight drops, not intel.

19. **Estimate a model's RAM + KV-cache footprint from its `config.json`
    (Sep 2026)**: when Brian asks "how much RAM does model X take," don't trust
    the marketing round-number (e.g. "2B" → MiniCPM5-2B is actually 2.52B because
    embeddings are untied). Pull `config.json` and compute:
    - **Params** = `num_hidden_layers × (q+k+v+o attention + gate+up+down MLP)
      + input_embeddings + lm_head`. Per-layer: `q=o=hidden²`,
      `k=v=hidden×num_key_value_heads×head_dim`, MLP = `3×hidden×intermediate_size`.
      `lm_head = vocab×hidden` if `tie_word_embeddings=false`, else 0.
    - **Weights bytes** = params × 2 (bf16/fp16) × 0.5 (Q4) or × 0.5 (int8 is ×1
      not ×0.5; Q4_K ≈ 0.5 bytes/param). MiniCPM5-2B: 2.52B → 5.0 GB bf16 / 1.26 GB Q4.
    - **KV cache per token** = `2 (K,V) × num_key_value_heads × head_dim × bytes`
      per layer × `num_hidden_layers`. At N tokens: × N. bf16 = 2 bytes.
    - **Hybrid attention** (Spark-X2.5-style "1 full + N sliding-window") means
      only the full-attention layers grow with context; sliding layers cache a
      fixed small window. So 1M-ctx KV is NOT `layers × 1M` — it's
      `full_attn_layers × 1M × per-layer + sliding_layers × window × per-layer`.
    - Check `config.json` `torch_dtype` for bf16 vs fp16 (2 bytes either way, but
      different format). GGUF Q6_K ≈ 6.5 GB for a 7B (penny's actual size).
    This gives an honest table (weights at each quant + KV at each ctx length)
    instead of a guess. For the exact per-file sizes, hit
    `huggingface.co/api/models/{id}` and sum `siblings[].size`.

## 📓 SEP 2026 DeepSeek Migration Timeline & Throughput Impact

See the `deepseek-standing-order` skill's `references/deepseek-migration-timeline-sep2026.md` for the complete timeline (reconstructed via agent_dreams + config backups + cron output + syslog), throughput impact analysis, and four-source forensic methodology.\\n\\n---\\n\\n## Reference Files

- `references/training-goal.md` — Brian's complete learning pipeline (ecosystem architect, Tagalog/Spanish/French quadrilingual, guitar with Stryper priority)
- `references/kilo-free-models-2026-09-14.md` — Live `kilo models` output, 17 :free models, non-Anthropic families, usage patterns

## Related Skills

- `msv-scraper-optimization` — Uses free LLM router for scraping
- `a2a-redesign-v2` — Agent communication uses free LLM router
- `echo-node-services` — Echo node hosts free LLM services
- `dl380-arc-b70-deployment` — GPU nodes for local inference complement
- `forensic-search-agent` — Deep research uses free LLM router