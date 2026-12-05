---
name: forensic-search
description: Forensic technical research with Scout-to-Miner fallback.
category: devops
tags: [forensic, search, research, exa-ai, searxng, domain-reputation, lexicon-learning, relevance-scoring]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Forensic Search Agent — Deep Technical Research Pipeline

**Trigger:** Use when you need authoritative technical intelligence — hardware specs, code workarounds, driver issues, API docs — not consumer marketing. The agent autonomously filters noise, scores relevance, and learns from feedback.

**Authority:** Altair (VP Infrastructure) — this is the canonical research pipeline for the fleet.

---

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Primary Mining │     │  Gatekeeper     │     │  Fallback       │
│  (SearXNG)      │────▶│  (Signal/Noise) │────▶│  (Exa AI)       │
│                 │     │                 │     │                 │
│ - Negative      │     │ - Lexicon       │     │ - Multi-domain  │
│   filters       │     │   scoring       │     │   discovery     │
│ - Trusted       │     │ - Threshold     │     │ - github.com    │
│   domains       │     │   >= 3          │     │ - stackoverflow │
│                 │     │                 │     │ - kernel.org    │
└─────────────────┘     └─────────────────┘     │ - intel.com     │
        │                     │                 └────────┬────────┘
        ▼                     ▼                      ▼
   High Signal          Noisy?                   Vaulted
   Results              ──────                    Domains
        │                Yes                     │
        ▼                                       ▼
   Return                     ┌─────────────────┐
   Structured                 │  Restricted     │
   JSON                      │  Mining         │
                             │  (SearXNG +     │
                             │   site:domain)  │
                             └────────┬────────┘
                                      ▼
                          Score & Rank (D+A+M+R)
                                      ▼
                          Structured JSON Output
                          (RankedResult schema)
                                      ▼
                          Agent Feedback → Lexicon EMA Update
```

---

## Core Pipeline

### Phase 1: Primary Mining
- Query SearXNG (Node Zero VPS) with automatic negative filters
- Inject trusted domains from `domain_reputation` table (`status='trusted'`)
- Negative filters: `-gaming -fps -review -buy -benchmark -deal -versus`

### Phase 2: Gatekeeper (Signal/Noise Evaluation)
- Score each result against dynamic lexicon (from `lexicon_weights` table)
- Signal markers: `github.com`, `pull request`, `issue`, `workaround`, `deprecated`, `segmentation fault`, `docs`, `commit`
- Noise markers: `gaming`, `fps`, `review`, `buy`, `benchmark`, `deal`, `best 2024/2025/2026`, `versus`
- Threshold: score >= 3 → accept; else trigger fallback

### Phase 3: Fallback (Exa AI Scout → Restricted Mining)
1. **Scout**: Exa AI neural search across 4 domain categories
   - Code repos: `github.com`, `gitlab.com`, `bitbucket.org`
   - Stack Overflow: `stackoverflow.com`, `serverfault.com`, `superuser.com`
   - Kernel/Driver: `kernel.org`, `freedesktop.org`, `phoronix-test-suite.com`
   - Vendor docs: `intel.com`, `amd.com`, `nvidia.com`
2. **Mine**: Restrict SearXNG to vaulted domains (`site:domain1 OR site:domain2`)

---

## Relevance Scoring (D + A + M + R)

```
S = (D × 0.4) + (A × 0.3) + (M × 0.2) + (R × 0.1)
```

| Factor | Formula | Weight |
|--------|---------|--------|
| **D** Signal Density | Σ lexicon weights for matched terms (case-insensitive), capped 0-10 | 0.4 |
| **A** Domain Authority | Pre-assigned: github=10, stackoverflow=9, intel=8, phoronix=7, default=3 | 0.3 |
| **M** Exact Match | Count of quoted query terms in content, 2 pts each, capped 10 | 0.2 |
| **R** Recency | 10 if 2024-2026, 7 if 2023, 4 if 2022, else 5 | 0.1 |

---

## Structured Output Schema

```json
{
  "search_metadata": {
    "query": "exact query used",
    "method": "primary_mining|scout_to_miner",
    "total_results": 4,
    "vaulted_domains": ["github.com", "intel.com"]
  },
  "ranked_results": [
    {
      "rank": 1,
      "relevance_score": 8.7,
      "url": "https://github.com/intel/ipex-llm/issues/42",
      "title": "Fix BMG-G31 segfault",
      "extracted_code_snippets": [
        {"code": "cmake -DGGML_SYCL=ON", "language": "bash"}
      ],
      "error_workarounds": "Required updating intel-compute-runtime to 24.x",
      "agent_confidence": "HIGH"
    }
  ]
}
```

---

## Domain Reputation (PostgreSQL)

```sql
CREATE TABLE domain_reputation (
    domain VARCHAR(255) PRIMARY KEY,
    success_count INT DEFAULT 0,
    fail_count INT DEFAULT 0,
    total_searches INT GENERATED ALWAYS AS (success_count + fail_count) STORED,
    success_rate FLOAT GENERATED ALWAYS AS (
        CASE WHEN (success_count + fail_count) > 0 
        THEN CAST(success_count AS FLOAT) / (success_count + fail_count) 
        ELSE 0 END
    ) STORED,
    status VARCHAR(50) DEFAULT 'probation', -- 'trusted', 'probation', 'banned'
    last_queried TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Auto-promotion: total_searches > 10 AND success_rate > 0.85 → 'trusted'
-- Auto-demotion: success_rate < 0.20 → 'banned'
-- Trusted domains auto-injected into primary mining queries: OR site:trusted1 OR site:trusted2
```

---

## Lexicon Learning (EMA)

```sql
CREATE TABLE lexicon_weights (
    term VARCHAR(255) PRIMARY KEY,
    weight FLOAT DEFAULT 1.0,
    category VARCHAR(50) DEFAULT 'signal', -- 'signal' or 'noise'
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**EMA Update (per agent feedback):**
- `was_useful=true` → `weight *= 1.1` (cap 10.0)
- `was_useful=false` → `weight *= 0.9` (floor 0.1)
- Category auto-inferred: terms like `gaming`, `fps`, `buy` → noise; others → signal

---

## Rate Limiting (Tenacity)

```python
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=10),
    stop=stop_after_attempt(4),
    retry=retry_if_exception_type(requests.exceptions.RequestException)
)
def safe_searxng_request(query: str) -> List[Dict]:
    response = requests.get(SEARXNG_URL, params={'q': query, 'format': 'json'}, timeout=15)
    response.raise_for_status()  # Triggers retry on 429/5xx
    return response.json().get('results', [])
```

---

## Authenticated-Gated Platform Investigation

When a target platform requires authentication (app.on-demand.io is a case study), web search and web_extract return junk or auth walls. Use this fallback pipeline:

### Phase 1: Extract Metadata from Raw HTML
Even auth-gated SPAs expose meta tags in the initial HTML `<head>`. Fetch with curl and parse:

```bash
curl -sL https://app.on-demand.io/ | grep -i "og:\|meta\|description\|title"
```

Key tags: `og:title`, `og:description`, `og:url`, `og:type`, `og:image` — these often contain the platform's own positioning statement.

### Phase 2: Identify JS Bundle Structure
SPAs load client-side JS bundles from `/assets/`. Fetch them and analyze:

```bash
curl -sL https://app.on-demand.io/ | grep -oP '(?<=src=")[^"]+\.js(?=")'
# Returns: /assets/index-BCbfEOSi.js etc.
curl -sL https://app.on-demand.io/assets/index-XXXX.js -o app.js
```

Then extract:
- **UI strings**: Template literals with `"` quotes containing user-facing text
- **API endpoints**: Search for `/api/v1/`, `/config/v1/`, `/chat/v1/` etc.
- **Component names**: PascalCase functions/classes reveal features
- **Third-party integrations**: PostHog, Stripe, Cloudinary, etc.

### Phase 3: CSS Class Name Reconnaissance
The CSS file reveals page routes and features via class names:

```bash
curl -sL https://app.on-demand.io/assets/index-XXXX.css -o app.css
grep -oP '\.([a-z][a-z0-9-]*[A-Z][a-zA-Z0-9-]*)' app.css | sort -u
```

Look for route-like names (e.g., `agents`, `billing`, `playground`, `pricing`, `voice-agents`, `web-chatbot-creator`) and component classes (e.g., `agentGridList`, `pluginGridList`, `playgroundInputRange`).

### Phase 4: Browser Vision for Screenshots
When you can access the login/welcome page, use `browser_vision` to extract:
- Platform name, tagline, company attribution
- UI layout, color scheme, navigation elements
- Social login options (reveals OAuth integrations)

### What You Can Learn Without Auth
From the OnDemand investigation, this pipeline yielded:
- **Platform description**: "Deploy large language models (LLMs), connect APIs, launch tools, and create serverless endpoints to power your agents" (from JS bundle)
- **Full feature list**: Agent management, plugin marketplace, BYOM, MCP deployment, voice agents, playground, billing, team management
- **API architecture**: REST endpoints across `/config/v1/`, `/chat/v1/`, `/plugin/v1/`, `/billing/v1/`, `/terminal/v1/`
- **Payment**: Stripe-based credit/plan system
- **Tech stack**: React + styled-components + CodeMirror + Tailwind
- **Company**: AIREV (from logo attribution)
- **Key integrations**: GitHub OAuth, Apple OAuth, Azure OAuth, Cloudinary, PostHog, Vercel Speed Insights

### Pitfall: Search Engine Noise
When searching for niche tech with common-word names (e.g., "OnDemand"), search engines return irrelevant results (On running shoes, OnDemandKorea, Spectrum On Demand). Use quoted queries: `"app.on-demand.io"`, `"by AIREV"`, and filter aggressively by domain.

---

## AnythingLLM Ingestion

```python
def ingest_to_anythingllm(title: str, text: str, metadata: Dict) -> bool:
    # 1. POST /api/v1/document/raw-text
    # 2. POST /api/v1/workspace/{slug}/update-embeddings
```

---

## Files

```
/home/successbrian/forensic_search_agent_v2.py    # Core agent (async)
/home/successbrian/forensic_search_tool_v2.py     # CrewAI BaseTool
/home/successbrian/scripts/verify_forensic_search.py  # Verification script
```

> 📎 `references/authenticated-platform-investigation.md` — Session detail: OnDemand platform investigation (2026-09-19)

---

## Database Schema (PostgreSQL - ecosystem_central)

```sql
-- Domain reputation
CREATE TABLE domain_reputation (...);

-- Lexicon weights with EMA
CREATE TABLE lexicon_weights (...);

-- Indexes
CREATE INDEX idx_domain_reputation_status ON domain_reputation(status);
CREATE INDEX idx_domain_reputation_success_rate ON domain_reputation(success_rate);
```

---

## Verification Checklist

- [ ] Syntax: both agent and tool files
- [ ] Scoring: high signal 7-9, junk 0-4, medium 3-6
- [ ] Signal eval: empty=False, junk=False, signal=True
- [ ] Exa discovery: returns [] without key
- [ ] Negative filters: -gaming -fps -review -buy...
- [ ] Fallback chain includes openrouter/free
- [ ] Free-only filter works
- [ ] Capability filter works
- [ ] CrewAI tool: schema + _run method
- [ ] Database tables exist
- [ ] Sync wrappers exist

---

## Usage

```python
from forensic_search_agent_v2 import ForensicSearchAgent

agent = ForensicSearchAgent()
result = agent.execute_search('"BMG-G31" "IPEX-LLM" "segmentation fault"')
# Returns ForensicSearchResponse with ranked results
```

```python
from forensic_search_tool_v2 import ForensicSearchTool

altair = Agent(
    tools=[ForensicSearchTool()],
    ...
)
```

---

## Environment Variables

```bash
export SEARXNG_URL="http://100.118.196.66:8888/search"   # agent SearXNG — verified working 2026-09-14
export EXA_API_KEY="***"
export DATABASE_URL="postgresql://successbrian@/ecosystem_central"
export ANYTHINGLLM_URL="http://k11-alpha:3001"
export ANYTHINGLLM_API_KEY="***"
export ANYTHINGLLM_WORKSPACE="agent-ecosystem"
```

---

## Working Endpoints & Fallbacks

The SEARXNG_URL above drifts. As of 2026-09-14 the agent instance at
`http://100.118.196.66:8888` is the live one; the local docker `searxng-alpha`
on `:8891` has dead engines (only hn_algolia works). When the configured
web_search/web_extract backends return junk, use the direct-API fallbacks
(SearXNG JSON, Wikipedia extract API, HN Algolia items API) documented in
`references/web-search-fallbacks.md`.

## Verification

Run: `python3 /home/successbrian/scripts/verify_forensic_search.py`

---

## Related Skills

- `intelligence-scouting` — broader intel gathering
- `deep-research-methodology` — multi-round research
- `kilo-gateway` — model access via Kilo Gateway