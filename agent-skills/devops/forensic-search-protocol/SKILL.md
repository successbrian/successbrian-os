---
name: forensic-search-protocol
description: Autonomous forensic search with Scout-to-Miner fallback.
category: devops
tags: [forensic-search, scout-to-miner, exa-ai, searxng, domain-reputation, lexicon-learning, anythingllm, intel-arc, ipex-llm]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Forensic Search Protocol

**Trigger:** Use when conducting deep technical research requiring code-level accuracy — hardware specs, driver issues, compiler flags, kernel logs, GitHub issues, stack traces. Automatically filters consumer noise and escalates to Exa AI Scout when SearXNG returns junk.

**Authority:** Altair (VP Infrastructure) — K11-Alpha hosted capability for entire fleet.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Forensic Search Pipeline                      │
├─────────────────────────────────────────────────────────────────┤
│  1. PRIMARY MINING                                               │
│     SearXNG (Node Zero) + negative filters + trusted domains    │
│     → Signal/Noise gatekeeper                                   │
│         │                                                       │
│         ▼ (if junk detected)                                    │
│  2. SCOUT DISCOVERY (Exa AI)                                    │
│     Multi-domain neural search:                                 │
│     • github.com, stackoverflow.com                             │
│     • kernel.org, freedesktop.org, phoronix-test-suite.com      │
│     • intel.com, amd.com, nvidia.com                            │
│     → Vault high-signal domains                                 │
│         │                                                       │
│         ▼                                                       │
│  3. RESTRICTED MINING                                           │
│     SearXNG restricted to vaulted domains (site: filters)      │
│         │                                                       │
│         ▼                                                       │
│  4. RELEVANCE SCORING (D+A+M+R)                                │
│     D=Signal Density, A=Domain Authority, M=Exact Match, R=Recency │
│         │                                                       │
│         ▼                                                       │
│  5. STRUCTURED OUTPUT                                           │
│     JSON with rank, score, code snippets, confidence            │
│         │                                                       │
│         ▼                                                       │
│  6. FEEDBACK LOOP                                               │
│     Domain reputation + Lexicon EMA learning                    │
│         │                                                       │
│         ▼                                                       │
│  7. ANYTHINGLLM INGESTION                                       │
│     Auto-ingest high-value findings to RAG                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. Relevance Scoring (D+A+M+R)

$$S = (D \times 0.4) + (A \times 0.3) + (M \times 0.2) + (R \times 0.1)$$

| Factor | Weight | Calculation |
|--------|--------|-------------|
| **D** Signal Density | 0.4 | Lexicon-weighted technical term density (case-insensitive) |
| **A** Domain Authority | 0.3 | Pre-assigned: github=10, stackoverflow=9, intel.com=8, phoronix=7, kernel.org=7 |
| **M** Exact Match | 0.2 | Quoted query terms found in content (2 pts each, max 10) |
| **R** Recency | 0.1 | 10 if 2024-2026, 7 if 2023, 4 if 2022, else 5 |

Output: 0-10 score → confidence bands (HIGH ≥7, MEDIUM 4-7, LOW <4)

### 2. Scout-to-Miner Fallback Protocol

| Phase | Action | Tool |
|-------|--------|------|
| **1. Primary** | SearXNG + negative filters (`-gaming -fps -review -buy -benchmark -deal -versus`) + trusted domains | SearXNG (Node Zero) |
| **Gatekeeper** | Signal evaluation: technical markers vs noise markers | `evaluate_signal_to_noise()` |
| **2. Scout** | Exa AI neural search across 4 domain sets | Exa AI API |
| **3. Miner** | SearXNG restricted to vaulted domains (`site:` filters) | SearXNG (Node Zero) |

**Exa Domain Sets:**
- `code_repos`: github.com, gitlab.com, bitbucket.org
- `stack_overflow`: stackoverflow.com, serverfault.com, superuser.com
- `kernel_driver`: kernel.org, freedesktop.org, phoronix-test-suite.com
- `vendor_docs`: intel.com, amd.com, nvidia.com

### 3. Domain Reputation (PostgreSQL)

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
```

**Auto-promotion:** `total_searches > 10 AND success_rate > 0.85` → `trusted`  
**Auto-demotion:** `success_rate < 0.20` → `banned`  
Trusted domains auto-appended to primary mining queries via `site:` filters.

### 4. Lexicon Weight Learning (EMA)

```sql
CREATE TABLE lexicon_weights (
    term VARCHAR(255) PRIMARY KEY,
    weight FLOAT DEFAULT 1.0,
    category VARCHAR(50) DEFAULT 'signal', -- 'signal' or 'noise'
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**EMA Update:** `useful=true` → weight × 1.1 (cap 10), `useful=false` → weight × 0.9 (floor 0.1)  
Signal markers boost D (Signal Density) score; noise markers penalize.

### 4. Structured Output Schema (Pydantic)

```json
{
  "search_metadata": {
    "query": "exact query used",
    "method": "scout_to_miner",
    "total_results": 4,
    "vaulted_domains": ["github.com", "stackoverflow.com"]
  },
  "ranked_results": [
    {
      "rank": 1,
      "relevance_score": 8.7,
      "url": "https://github.com/intel/ipex-llm/issues/42",
      "title": "Fix BMG-G31 segfault in IPEX-LLM",
      "extracted_code_snippets": [
        {"code": "cmake -DGGML_SYCL=ON", "language": "bash"}
      ],
      "error_workarounds": "Required updating intel-compute-runtime to 24.x",
      "agent_confidence": "HIGH"
    }
  ]
}
```

### 5. Rate Limiting (Tenacity)

```python
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=10),
    stop=stop_after_attempt(4),
    retry=retry_if_exception_type(requests.exceptions.RequestException)
)
def safe_searxng_request(url, params):
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()
```

### 6. AnythingLLM Ingestion

```python
# Upload document
POST /api/v1/document/raw-text
Headers: Authorization: Bearer <KEY>
Body: { "textContent": "...", "title": "...", "metadata": {...} }

# Trigger embedding update
POST /api/v1/workspace/{workspace_slug}/update-embeddings
```

### 7. Lexicon EMA Learning

```python
# When agent marks result useful/not useful:
if useful:
    weight = min(weight * 1.1, 10.0)  # Boost signal markers
else:
    weight = max(weight * 0.9, 0.1)   # Penalize noise markers
```

---

## Infrastructure

| Component | Location | Spec |
|-----------|----------|------|
| **SearXNG** | Node Zero (82.29.155.117:8080) | Self-hosted |
| **Exa AI** | API (cloud) | Neural search |
| **PostgreSQL** | Alpha (K11-Alpha) | `ecosystem_central` |
| **AnythingLLM** | K11-Alpha:3001 | Workspace: `agent-ecosystem` |
| **GPU Inference** | DL380 Node 1/2 | 2× Arc Pro B70 32GB, 64GB VRAM, IPEX-LLM |

---

## Deployment

```bash
# K11-Alpha
pip install psycopg2-binary tenacity requests crewai

export SEARXNG_URL="http://82.29.155.117:8080/search"
export EXA_API_KEY="***"
export DATABASE_URL="postgresql://successbrian@/ecosystem_central"
export ANYTHINGLLM_URL="http://k11-alpha:3001"
export ANYTHINGLLM_API_KEY="***"
export ANYTHINGLLM_WORKSPACE="agent-ecosystem"

# CrewAI integration
from forensic_search_tool_v2 import ForensicSearchTool
altair = Agent(..., tools=[ForensicSearchTool(), ...])
```

---

## Files

| File | Purpose |
|------|---------|
| `forensic_search_agent_v2.py` | Core agent with full pipeline |
| `forensic_search_tool_v2.py` | CrewAI BaseTool integration |

---

## References

- `references/forensic-research-protocol.md` — SOP for research methodology
- `references/forensic-fallback-protocol.md` — Self-correction loop
- `references/intel-arc-b70-q6-models.md` — Optimal 70B Q6 models for Arc B70
- `references/llama-cpp-sycl-build-run.md` — llama.cpp SYCL build for Arc B70
- `references/dl380-arc-b70-deployment.md` — DL380 GPU deployment
- `references/oculink-egpu-deployment.md` — OCuLink eGPU for K11/Aoostar

---

## Pitfalls

- **Exa AI category bug:** `category="github"` throws 400. Must use `includeDomains=["github.com", ...]` instead.
- **SearXNG connection:** Use dummy DNS mock in tests (`socket.getaddrinfo` mock for `dummy` host).
- **Recency scoring:** Defaults to 5 if no year detected; add year to query for accuracy.
- **Case sensitivity:** Lexicon matching must be case-insensitive (`term.lower() in content`).
- **Tenacity retries:** Mock SearXNG in tests (mock DNS for `dummy` host).
- **Domain reputation:** Only auto-promotes after 10+ searches; cold start needs manual seed.