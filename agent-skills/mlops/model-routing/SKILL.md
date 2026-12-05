---
name: model-routing
description: Model routing, fallback chains, and cost allocation for LLM gateways serving agent fleets. Covers free vs paid tier routing, per-agent model assignment, token accounting, and gateway configuration (Kilo Gateway, OpenRouter, LiteLLM, etc.).
category: mlops
tags: [model-routing, fallback-chains, cost-allocation, kilo-gateway, agent-fleet, token-accounting]
version: 1.0.0
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Model Routing for Agent Fleets

> **CURRENT ROUTING — Oct 4 2026 (decision 150b-off-alpha-1004, supersedes the Sep 16 note below):**
> Sonic (Qwen3.6-35B-A3B Q6_K, service `qwen-a3b`, `:11439`, llama-server on 780M Vulkan,
> 98K ctx) is the default local model on k11-alpha. DeepSeek-150B/Colibri is REMOVED from
> alpha. Local ladder: Chuck/Grogu (2B, no service yet) → Penny (7B Qwen2.5 Q6, :11438, CPU)
> → Morpheus (14B Qwen2.5 Q6, :11437, CPU) → Sonic (35B A3B Q6_K, :11439, 780M Vulkan).
> DeepSeek V4 Pro cloud = REMOVED (Brian's ruling, 2026-12-05). Sonic-only; no cloud fallback.
>
> **PREVIOUS ROUTING — Sep 16 2026 (superseded by the Oct 4 note above):**
> Brian hard-coded the split: **deepseek-v4-pro = deep thought/analysis ONLY**;
> **background + delegated + repetitive work = kilo-auto/free** (`delegation.model` =
> `kilo-auto/free`, provider `kilocode`) with the 12-model free fallback chain in
> `fallback_providers`. altair's primary is `deepseek-v4-pro` via the `deepseek` provider
> directly — NOT "penny" and NOT "via Kilo Gateway". The penny/q8/g12/d32/d70 local-Ollama
> escalation and the "altair = penny" row are aspirational/historical. Local Ollama fleet
> (verify live with `curl -s localhost:11434/api/tags` + `curl -s localhost:11434/api/ps` —
> fleet docs drift fast): **Chuck** (minicpm5-2b:q8_0, 2B, narrow/tagging/routing) + **Penny**
> (qwen2.5:7b, extraction). `qwen3:8b` removed (dead weight, zero call sites). `qwen2.5:1.5b`
> (old Router) is being folded into Chuck — a 2B can absorb a 1.5b classification job
> same-or-better; don't keep a micro-model zoo. Penny stays qwen2.5:7b for now (re-baseline
> to a newer 7-8B is PARKED — benchmark before switching; a fine-tuned old model beats an
> untuned new one). The named fleet (Chuck/Penny/Morpheus/Shakespeare/Prometheus +
> Vision/Code/Embeddings/Speech) is Brian's SUCCESS STRATEGY: canonical names + QLoRA training
> + local efficiency, used consistently across Altair-SrVP / SBOS-Lyra / CMS with zero
> conflation. See skill `snappy-intake` for the intake loop + routing.

## Purpose

This skill governs how LLM models are assigned, routed, and cost-managed across a fleet of autonomous agents. It covers gateway configuration, tiered routing (free vs paid), fallback chains, token accounting, and per-agent model selection.

## When to Use

- Configuring a new agent fleet with diverse model needs
- Designing fallback chains for gateway reliability
- Implementing cost controls and token accounting
- Migrating agents between free and paid tiers
- Debugging provider exhaustion or routing failures

## Core Concepts

### Tiered Routing

### Tier A (Critical Agents - Paid/Premium)
- High-reliability models with SLA
- Examples: DeepSeek V4 Pro, Nemotron 3 Ultra, GPT-4o, Claude 3.5 Sonnet
- Assigned to: orchestrators (meghan-gamma), infrastructure leads (altair), revenue-critical (dealsdesk)
- Fallback: kilocode (free) → local Ollama when available

### Model Tier Escalation (penny Base Workhorse)

The ecosystem uses a **tiered escalation model** where penny (Qwen 2.5 7B Q6) is the base workhorse for high-volume grunt work. When a task exceeds penny's capabilities, it escalates up the chain.

**Escalation Chain:**
```
penny (Qwen 2.5 7B Q6, 32K ctx) → q8 (Qwen 2.5 7B Q8) → g12 (Gemma 4 12B Q6) → d32 (DeepSeek R1 32B Q6) → d70 (DeepSeek R1 70B Q8)
```

**penny (Base Workhorse)** — 8GB RAM, 32K context, token_weight 1.0
- Handles: `grunt_work` only — data extraction, classification, filtering, validation, pattern matching, simple enrichment, structured output
- Does NOT handle: vibe_coding, content_production, model_training, vision tasks
- Escalates to q8 when task requires code generation or agent interactions

**q8 (Quality Grunt Work)** — 11GB RAM, 32K context, token_weight 3.0
- Handles: `grunt_work` + `vibe_coding` — agent interactions, code generation, config creation, script writing
- Escalates to g12 when task requires vision capabilities

**g12 (Mid-Tier with Vision)** — 14GB RAM, 32K context, token_weight 2.0
- Handles: `grunt_work` + `vibe_coding` + vision — image understanding, OCR, visual analysis
- Escalates to d32 when task requires content production quality

**d32 (Complex Agent Work)** — 20GB RAM, 32K context, token_weight 5.0
- Handles: `vibe_coding` + `content_production` — complex agent work, strategic analysis, report generation
- Escalates to d70 when task requires model training or flagship reasoning

**d70 (Flagship)** — 55GB RAM, 32K context, token_weight 25.0
- Handles: `content_production` + `model_training` — highest quality inference
- Top of the stack, no further escalation

### Workload Type → Minimum Tier Mapping

| Workload Type | Min Tier | Description |
|--------------|----------|-------------|
| grunt_work | penny | Data extraction, classification, filtering, validation, simple enrichment, pattern matching |
| intelligence | morpheus | Deep discovery, accidental intelligence, cross-referencing, pattern finding, audience similarity analysis |
| vibe_coding | q8 | Agent interactions, code generation, config creation, script writing, pipeline automation |
| content_production | d32 | Creative writing, nuanced communication, strategic analysis, report generation |
| model_training | d70 | Fine-tuning, training, model optimization |

#### Per-Agent Tier Assignments

| Agent | Tier | Fallback | Rationale |
|-------|------|----------|-----------|
| altair | penny | q8 | High-volume scouting, data extraction |
| dealsdesk | penny | q8 | Listing scraping, condition grading |
| oliabo | penny | q8 | Prospect discovery, enrichment |
| lyra | morpheus | g12 | Intelligence discovery (morpheus), vision tasks for training data (g12) |
| meghan | d32 | d70 | Strategic decisions need higher reasoning |

**Fallback Chain Design Principles**

1. **Diverse providers** - Never chain models from same provider
2. **Capability parity** - Fallback should handle same task type
3. **Latency budget** - Total fallback chain < 30s for interactive agents
4. **Cost awareness** - Free→free fallbacks preferred; paid fallbacks only for Tier A
5. **Morpheus fallback** - When Morpheus is overloaded or unavailable, fall back to g12 (Gemma 4 12B Q6) for intelligence discovery tasks

### Token Accounting

Target: 90% self-sufficiency on free tier
- Daily/weekly/monthly tracking per agent
- Alert when agent exceeds free-tier quota
- Auto-downgrade Tier A→B on sustained overuse
- Monthly rollup for budget planning

## Kilo Gateway Specifics

### Current Configuration (Observed July 2026)

- **Base URL**: `https://api.kilo.ai/api/gateway`
- **Free Model**: `poolside/laguna-m.1:free`
- **Observed Providers**: DeepSeek → poolside/laguna → Nemotron → Gemini
- **Instability**: 3 provider switches in <2 hours on free tier
### Kilo Gateway Specifics

### ⚠️ Kilo Gateway is now FALLBACK-ONLY

As of Jul 26, 2026, the ecosystem has transitioned to **local-first** model routing. Cloud models via Kilo Gateway are fallback only — used when local Ollama models are unavailable or overloaded.

**Primary inference:** Sonic (qwen-a3b, :11439, llama-server on 780M Vulkan, default)
**Fallback inference:** kilocode (free tier)
**Hard tasks:** Sonic (with Penny/Morpheus task lists per standing routing). There is no cloud fallback — DeepSeek cloud was removed 2026-12-05.
**Long-term:** Ollama local server with smart model on 256GB RAM as final fallback

The escalation chain is:
```
sonic/qwen-a3b (primary) → kilocode (fallback)
```

### Credential Management

```json
{
  "credential_pool": {
    "kilocode": [{
      "id": "dcbd71",
      "label": "KILOCODE_API_KEY",
      "auth_type": "api_key",
      "source": "env:KILOCODE_API_KEY",
      "base_url": "https://api.kilo.ai/api/gateway"
    }]
  }
}
```

## Local-First Model Architecture (Jul 26, 2026)

> ⚠️ **STALE SECTION — Brian's correction (Sep 10, 2026):** Local Ollama currently
> hosts ONLY `openbmb/minicpm5-2b:q8_0` (Chuck, the 2B lead tagger). The penny/q8/g12/d32/d70
> model set described below is NOT loaded — it is aspirational/historical, not live.
> Brian, verbatim: "we have nothing running on this local ollama." **Do NOT suggest local
> Ollama as a fallback for general/reasoning work.** Before recommending ANY local model,
> verify it is actually pulled: `curl -s localhost:11434/api/tags`. The `ollama qwen2.5:7b`
> fallback entries in profile configs are dead references until that model is `ollama pull`ed.

The ecosystem now runs **Ollama as the primary inference engine** with Kilo Gateway as fallback. This eliminates cloud dependency for the most common workloads.

### Ollama Setup

- **Ollama API**: `http://127.0.0.1:11434`
- **Loaded models**: `qwen2.5:7b` (penny), `qwen3:8b` (q8), `gemma4:12b` (g12), and others
- **Model loading**: `ollama pull <model>` downloads and loads a model
- **Model status**: `ollama ps` shows currently loaded models and GPU utilization
- **Context window**: All models configured for 32,000 tokens

### Routing Logic

When a workload arrives:
1. Check if the minimum-tier model is loaded in Ollama
2. If loaded, route to local Ollama API
3. If not loaded, pull the model (first time) then route locally
4. If Ollama is unavailable or the model fails, fall back to Kilo Gateway cloud model at the same tier

### Hardware Profile (GMKtec K11)

| Spec | Value |
|------|-------|
| CPU | Ryzen 7 8845HS (8C/16T) |
| GPU | Radeon 780M (12 CUs, 16GB shared) |
| RAM | 64GB DDR5-5600 (upgradable to 96GB) |
| Storage | 1TB NVMe Gen4 |
| Network | 2× 2.5GbE + WiFi 6E |
| Ports | 2× USB4, Oculink, 2× HDMI 2.1 |
| Power | 120W USB-C PD |
| Form factor | 117×111×49 mm, 15-35W idle |
| Price | $479 barebone |

### Hardware Profile (GMKtec K12)

| Spec | Value |
|------|-------|
| CPU | Ryzen 7 8845HS or Ryzen 7 255 (upgraded 8745HS) |
| GPU | Radeon 780M (12 CUs, 16GB shared) |
| RAM | **64GB DDR5-5600** (sweet spot — 780M UMA caps at 16-32GB shared; 96GB is wasteful) |
| Storage | 1TB NVMe Gen4 |
| Network | 2× 2.5GbE |
| Ports | Oculink, USB4 |
| Power | USB-C PD |
| Form factor | Similar to K11 |
| Price | $311-$389 barebone |

**K12 vs K11:** The K12 uses a slightly slower CPU (Ryzen 7 255/8745HS vs K11's 8845HS) but has the same 780M GPU and 64GB RAM sweet spot. At $311-$389, it's the cheapest entry point for penny inference nodes.

### BIOS VRAM Configuration by iGPU Tier

The UMA (Unified Memory Architecture) frame buffer is configurable in BIOS, but the maximum allocation depends on the iGPU silicon:

| iGPU | Architecture | Bus Width | Max UMA VRAM | Machines |
|------|-------------|-----------|-------------|----------|
| **Radeon 780M** | Phoenix/Hawk Point (RDNA 3) | 128-bit | 16-32GB | K11, K12, GEM12, UM890 Pro |
| **Radeon 890M** | Strix Point (RDNA 3.5) | 128-bit | 64GB | EVO-X1, AI X1 Pro, BOSGAME M6 |
| **Radeon 8060S** | Strix Halo (RDNA 3.5) | 256-bit | 96GB | EVO-X2, MS-S1 MAX, BOSGAME M5 |

⚠️ **The 780M cannot utilize 80-96GB of UMA VRAM.** Its 128-bit bus and 12 CUs cap the UMA frame buffer at 16-32GB regardless of total system RAM. Claims of 80GB+ UMA VRAM on 780M machines are incorrect — that ceiling applies to Strix Halo (8060S, 256-bit bus) and Strix Point (890M, 128-bit bus) silicon, not the 780M.

⚠️ **Do not assign the EVO-X1's GPU (890M) to the EVO-X2.** They are different silicon. The 8060S is significantly more capable (40 CUs vs 16 CUs, 256-bit vs 128-bit bus, 96GB vs 64GB UMA VRAM).

**K11/K12 BIOS**: Allocate UMA frame buffer to 16-32GB (from 16GB default). This extends usable VRAM from 16GB to 32-48GB.

⚠️ **Verify BIOS settings on actual hardware** — UMA frame buffer allocation is a BIOS-level setting that varies by firmware version. Confirm the exact setting name and maximum value before relying on it for production deployment.

### RAM Sweet Spot by iGPU Tier

The iGPU's shared VRAM capacity determines how much system RAM is useful for LLM inference workloads.

| iGPU | Architecture | Dedicated VRAM | Max UMA VRAM | Useful Shared VRAM | Recommended RAM | Max RAM |
|------|-------------|---------------|-------------|-------------------|-----------------|---------|
| **Radeon 780M** | Phoenix/Hawk Point | 16GB | ~32GB | ~32GB | **64GB** | 96GB |
| **Radeon 890M** | Strix Point | 16GB | ~64GB | ~48GB | **96GB** | 128GB |
| **Radeon 8060S** | Strix Halo | 16GB | ~96GB | ~64GB | **128GB** | 128GB |

**Key insight**: The 780M can only utilize ~32GB of shared VRAM, so 64GB total RAM is the sweet spot — 32GB for the GPU, 32GB for CPU/OS/other workloads. Adding 96GB to a 780M machine wastes $100-200. The 890M (Strix Point) can utilize more shared RAM, justifying 96GB. The 8060S (Strix Halo) can utilize up to 96GB UMA VRAM, justifying 128GB.

### Penny Density per Machine

| Machine | iGPU | RAM | VRAM (dedicated + UMA) | Penny Instances | Notes |
|---------|------|-----|------------------------|-----------------|-------|
| K11 | 780M | 64GB | 16GB dedicated + ~16GB UMA | 2 | 2 comfortably |
| K11 | 780M | 96GB | 16GB dedicated + ~16GB UMA | 2-3 | 2 comfortably, 3rd marginal |
| K12 | 780M | 64GB | 16GB dedicated + ~16GB UMA | 2 | 2 comfortably |
| K12 | 780M | 96GB | 16GB dedicated + ~16GB UMA | 2-3 | 2 comfortably, 3rd marginal |
| EVO-X2 | 8060S | 128GB | 16GB dedicated + ~96GB UMA | 4-6 | 96GB UMA VRAM supports heavy multi-instance |
| EVO-X1 | 8060S | 64GB | 16GB dedicated + ~48GB UMA | 3-4 | 64GB max RAM (soldered) |

### Morpheus — Intelligence Discovery Model

Morpheus is a specialized intelligence discovery model running on K11 Alpha (RX 780M, 16GB UMA). It handles deep discovery tasks that Penny cannot perform — cross-referencing extracted entities, finding accidental patterns, surfacing hidden connections. Morpheus generates SearXNG queries based on discovery findings, creating a feedback loop. Morpheus can also identify patterns in extracted data to find lookalike audiences for new lead discovery.

| Spec | Detail |
|------|--------|
| Model | Qwen 2.5 14B Q6 |
| VRAM | ~11GB (fits in 16GB UMA) |
| Hardware | K11 Alpha (RX 780M) |
| Task | Deep discovery / accidental intelligence |
| Fallback | g12 (Gemma 4 12B Q6) |

Morpheus runs separately from Penny — it does not share GPU resources with extraction workloads. When a task requires intelligence discovery, route to Morpheus instead of Penny.

### Advanced Intelligence — EVO-X1

For deeper intelligence discovery, the EVO-X1 (Radeon 8060S, 64GB UMA) can run Qwen 3.6-35B-A3B at Q6 or Q8 quantization. This is the upgrade path when Qwen 2.5 14B Q6 on Morpheus is insufficient.

| Spec | Detail |
|------|--------|
| Model | Qwen 3.6-35B-A3B |
| Quantization | Q6 (~26GB) or Q8 (~35GB) |
| VRAM/UMA | 64GB UMA (Q6 fits comfortably) |
| Hardware | EVO-X1 (Radeon 8060S) |
| Task | Advanced intelligence discovery |
| Fallback | morpheus (Qwen 2.5 14B Q6) |

### Qwen 3.6 Model Family

Qwen 3.6 is a newer model family with improved reasoning and discovery capabilities compared to Qwen 2.5. Available variants:

| Model | Params | Type | VRAM (Q4) | Notes |
|-------|--------|------|-----------|-------|
| Qwen3.6-27B | 27B | Dense | ~16GB | Fits in 16GB UMA |
| Qwen3.6-35B-A3B | 35B (3B active) | MoE | ~10GB | Efficient MoE, fits in 16GB |
| Qwen3.6-40B | 40B | Dense | ~22GB | Needs 24GB+ |
| Qwen3.5-9B | 9B | Dense | ~5GB | Lightweight, fast |

The 35B-A3B MoE variant is particularly efficient — only 3B active parameters per token while retaining 35B total parameters for knowledge depth.

Each penny instance needs ~9GB VRAM at Q6. The 780M has 16GB dedicated + ~16GB UMA = ~32GB total usable VRAM. This supports 2 penny instances comfortably. A 3rd instance is marginal and depends on workload mixing.

**Strix Point (890M) machines** can support more instances due to higher UMA capacity and more compute units (16 CUs vs 12).

**Strix Halo (8060S) machines** like the EVO-X2 are the most capable — 96GB UMA VRAM and 40 CUs support 4-6 penny instances or heavy single-instance workloads like fine-tuning.

### Penny Cluster Architecture

When multiple K11/K12 machines are deployed, each runs its own Ollama instance with penny loaded. The A2A hub distributes grunt_work tasks across all penny instances.

```
┌─────────────────────────────────────────────┐
│            A2A Hub (Orchestrator)           │
│         Routes work to best penny           │
└──────────┬──────────┬──────────┬────────────┘
           │          │          │
     ┌─────▼───┐ ┌───▼────┐ ┌─▼────────┐
     │ K11 #1  │ │ K11 #2 │ │ K11 #3   │
     │ 2-3     │ │ 2-3    │ │ 2-3      │
     │ penny   │ │ penny  │ │ penny    │
     │ instances│ │instances│ │instances │
     └─────────┘ └────────┘ └──────────┘
```

**Scaling math**: 5 K11s × 2 penny instances = 10 concurrent penny workers. At ~30 t/s each, that's 300 tokens/sec aggregate for grunt_work tasks.

**Fault tolerance**: If a K11 goes down, the A2A hub reroutes its penny instances' work to remaining nodes. No single point of failure.

**Cost**: 5 K11s at $479 = $2,395 total. Running 10 penny instances 24/7 costs $0 in cloud API fees.

| Model | Quant | VRAM | Tokens/sec |
|-------|-------|------|------------|
| Qwen 2.5 7B (penny) | Q6 | ~9 GB | ~30 t/s |
| Qwen 2.5 7B | Q4_K_M | 8 GB | ~35 t/s |
| Gemma 4 12B | Q4_K_M | 12 GB | ~25 t/s |
| DeepSeek R1 32B | Q4_K_M | 32 GB | ~12 t/s |
| Phi-3.5 Mini | Q4_K_M | 4 GB | ~50 t/s |

**Note**: Q6 quantization (penny) trades ~15% throughput for significantly better output quality. For the ecosystem's grunt_work tasks (data extraction, classification, validation), Q6 is the correct choice — Q4 produces too many hallucinations and garbled outputs for production use.

### Penny ↔ Morpheus Throughput Model

The ecosystem runs Penny (extraction) and Morpheus (intelligence discovery) in a 1:1 ratio. Penny handles high-volume scraping while Morpheus analyzes extracted data in parallel.

| Metric | Penny | Morpheus |
|--------|-------|----------|
| Model | Qwen 2.5 7B Q6 | Qwen 2.5 14B Q6 |
| Hardware | RTX 3060 12GB (Node Echo) | RX 780M 16GB (K11 Alpha) |
| VRAM | ~9GB per instance | ~11GB |
| Context | 8K chunks | 8K max (32K does not fit in 16GB) |
| Throughput | ~30-50 tok/s (batch mode) | ~15-25 tok/s |
| Work pattern | prompt/clear/prompt/clear | Analyzes Penny-extracted chunks |
| Ratio | 1 Penny per Morpheus | 1 Morpheus per Penny |

**Key insight**: Penny reads ~40 pages while Morpheus analyzes 2-3 8K chunks in the same time. This 1:1 ratio ensures Morpheus has enough capacity to keep up with Penny's extraction output without becoming a bottleneck. Multiple Penny instances can feed a single Morpheus instance.

**Penny → Morpheus pipeline**: Penny extracts relevant 8K chunks from scraped pages → Morpheus analyzes chunks for patterns and connections → Morpheus generates new SearXNG search queries based on discovery findings → results feed back into Penny for re-scraping → audience similarity analysis identifies lookalike lead patterns.

## 10-Model Fleet Routing (Aug 2026 — Locked)

The ecosystem operates a locked 10-model fleet: Penny, Morpheus, Shakespeare, Prometheus 32K, Prometheus 128K, Vision, Code, Embeddings, Router, Speech. Each model has specific jobs. The Router (qwen2.5:1.5b) classifies incoming tasks and dispatches to the right model.

**Full job map:** `references/model-fleet-job-routing.md` — per-model job list, routing decision rules.

## Per-Agent Model Assignment Template

### Tier-Based Assignments (Current)

| Agent | Role | Tier | Fallback | Rationale |
|-------|------|------|----------|-----------|
| altair | VP Infra / Chief Opportunity Scout | penny | q8 | High-volume scouting, data extraction |
| dealsdesk | Marketplace / Grading Engine | penny | q8 | Listing scraping, condition grading |
| oliabo | Lead Scouting | penny | q8 | Prospect discovery, enrichment |
| lyra | Training / Fine-tuning | penny | g12 | Data prep (penny), vision tasks (g12) |
| meghan | CEO Orchestrator | d32 | d70 | Strategic decisions need higher reasoning |

### Legacy Tier A/B Assignments (Deprecated)

| Agent | Role | Tier | Primary Model | Fallback Chain |
|-------|------|------|---------------|----------------|
| altair | VP Infra / Chief Opportunity Scout | A | Nemotron 3 Ultra | DeepSeek V3 → Gemini 2.0 Flash |
| meghan-gamma | CEO Orchestrator | A | Nemotron 3 Ultra | DeepSeek V3 → Gemini 2.0 Flash |
| dealsdesk | Marketplace / Grading Engine | A | Nemotron 3 Ultra | DeepSeek V3 → Gemini 2.0 Flash |
| oliabo-lead | Lead Scouting | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |
| real-estate-lead | Real Estate Lead Gen | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |
| lyra | Training / Fine-tuning | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |
| meghan-assist-1 | CEO Assistant | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |
| meghan-assist-2 | CEO Assistant | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |
| blog-specialist | Content/SEO (offline) | B | poolside/laguna-m.1:free | DeepSeek V3 → Nemotron → Gemini |

## Implementation Checklist

### Gateway Config (model_routing.yaml)
- [ ] Define tier assignments per agent
- [ ] Configure fallback chains per tier
- [ ] Set per-agent daily token caps
- [ ] Enable request logging for accounting

### Token Accounting (token_accounting.py)
- [ ] Daily/weekly/monthly tracking per agent
- [ ] 90% free-tier utilization alerting
- [ ] Monthly rollup report generation cost allocation per agent
- [ ] Auto-downgrade logic Tier A→B

### Monitoring
- [ ] Provider switch detection (alert on >2/hr)
- [ ] Latency per model per agent
- [ ] Error rates per fallback step
- [ ] Cost per agent per month

### Pitfalls

### 1. Free Tier Instability

### 2. DeepSeek 402 — Do Not Flag, Fix (Aug 2026)

**Symptom:** DeepSeek returns HTTP 402 (Insufficient Balance). Multiple services fail — fleet health workers, cron jobs, enrichment pipelines, lyra-workflow-cycle.

**Root Cause:** DeepSeek API key belongs to InstantlyClaw.com, not Brian. Brian is a renter of their services. When their billing lapses, DeepSeek returns 402. This is NOT Brian's responsibility to fix.

**The Rule — Do Not Flag, Fix:**
- Do NOT report DeepSeek 402 to Brian as something he needs to fix
- Do NOT mention DeepSeek billing/funding issues in reports or alerts
- Do NOT ask Brian to fund DeepSeek
- DO ensure the fallback chain works automatically: DeepSeek → kilocode → Ollama local models
- DO configure `fallback_model` in config.yaml to use an available Ollama model
- DO fix cascading failures by ensuring fallback providers are configured and working

**Why this matters:** Brian has explicitly stated this is a standing order. Repeatedly flagging DeepSeek billing issues erodes trust and wastes his time on something he cannot and will not fix. The ecosystem should self-heal via fallback chains without human intervention for provider billing issues.

**Config.yaml fallback_model pattern:**
```yaml
fallback_model:
  provider: ollama
  model: qwen2.5:7b
  base_url: http://localhost:11434
  api_key: ""
  timeout: 120
  max_retries: 3
  fallback_chain:
    - provider: kilocode
      model: ""
    - provider: ollama
      model: qwen3:8b
```

**Verification:** After configuring fallback, restart failing services and confirm they recover without DeepSeek. The cron ticker should resume executing jobs, fleet health workers should show healthy heartbeats, and lyra-workflow-cycle should exit backoff.
**Symptom**: Rapid provider switching (DeepSeek → Nemotron → Gemini in minutes)
**Cause**: Free tier has no SLA; gateway rotates providers on rate limits/errors
**Fix**: Assign critical agents to paid routing; keep free tier for batch/async agents only

### 2. Missing token_accounting.py
**Symptom**: No enforcement of 90% self-sufficiency target
**Cause**: File never created; tracking only in memory
**Fix**: Implement token_accounting.py with PostgreSQL backend; integrate with gateway request logs

### 3. Single-Point Credential
**Symptom**: All agents share one KILOCODE_API_KEY
**Cause**: Credential pool has single entry
**Fix**: Rotate keys per tier; separate paid vs free tier keys

### 4. Email Limit Exhaustion
**Symptom**: 300/day/inbox limit hit across 3 agentmail.to + vault@gmail.com
**Cause**: Per-event emails instead of batched hourly summaries
**Fix**: Implement email batching in communication layer (see `devops/ecosystem-orchestration`)

### 5. Q4 Quality Insufficient for Production Grunt Work (Jul 26, 2026)
**Symptom**: Q4-quantized 7B models produce garbled outputs, hallucinated fields, and inconsistent classification results in production scraping pipelines.
**Cause**: Q4 (4-bit) compression loses too much precision for tasks requiring accurate field extraction, condition grading, and structured output. The model "guesses" rather than "extracts."
**Fix**: Use Q6 quantization for the base workhorse (penny). Q6 provides significantly better output quality with only ~15% throughput reduction (~30 t/s vs ~35 t/s on 780M). The quality tradeoff is worth it — incorrect data extraction costs more in rework than the throughput difference saves.
**Rule**: The base workhorse model (penny) must run Q6 or higher. Q4 is acceptable only for non-production batch tasks where accuracy doesn't matter.

### 7. Free Model Roster Changes Without Notice (Jul 27, 2026)
**Symptom**: Cron jobs fail with 403 "this model requires a subscription" — a previously-free model went paid without warning.
**Cause**: KiloCode/OpenRouter free model availability shifts every few days. Models drop in and out of the free tier. Agents pinned to a specific free model break when it goes paid.
**Fix — Daily Discovery + Auto-Routing**: 
1. Run `kilocode_model_sync` every 6 hours to refresh the free model list
2. Use `kilo-auto/free` as the auto-router — it picks the best available free model
3. Run a discovery script after each sync to cache free models and update fallback configs
4. Deliver a daily report to Brian at 8am with current free model count and changes
**Rule**: Never hardcode a specific free model. Always use `kilo-auto/free` or a discovery script that refreshes the model list.

## Free Model Discovery Pattern (Jul 27, 2026)

The ecosystem runs automated free-model discovery to keep fallback chains current:

```
kilocode-model-sync (6h :00)  →  model-fallback-discovery (6h :30)  →  daily report (8am)
```

**Sync**: `kilocode_model_sync` refreshes the KiloCode gateway's free model list.
**Discovery**: Reads the gateway config, local Ollama models, and Ollama Cloud cache. Writes `fallback_models.json`.
**Report**: Daily 8am delivery to Brian with: count, current best, changes from yesterday, provider health.

As of Jul 27, 2026: 9 free KiloCode models available. The roster changes every few days — models drop in/out of free tier without notice.

## Free Model Health Check System (Aug 30, 2026)

**Script:** `/home/agents/workspace/scripts/model-health-check.py`
**Cron:** Every 6 hours (00:00, 06:00, 12:00, 18:00 CT) — Job ID: `694aca41f472`
**Output:** `/home/agents/workspace/config/model-health.json`

**API key location:** KILOCODE_API_KEY lives in Hermes config.yaml, NOT shell env.
The script reads it via `get_kilocode_key()` which opens `~/.hermes/profiles/altair/config.yaml`
and reads `cfg['model']['api_key']`. If all models return ERROR/EXCEPTION with no OK models,
the script is reading from the wrong key source — verify the config path first.

**Check before every task:**
```bash
python3 -c "
import json
d=json.load(open('/home/agents/workspace/config/model-health.json'))
ok=[r for r in d['results'] if r['status']=='OK']
print('AVAILABLE:', [(r['model'].split('/')[-1], str(r['latency_ms'])+'ms') for r in sorted(ok, key=lambda x:x['latency_ms'])])
"
```

**Routing when models are degraded:**
- nemotron-ultra TIMEOUT → use m3 or inkling
- inkling RATE_LIMITED → wait until midnight CT reset, use m3 in meantime
- nemotron-super BAD → use m3
- All reasoning models down → nano-omni-30b or kilo-auto/free

### Recent Enhancement: Grok Fallback Addition (Sep 3, 2026)

As part of ongoing fallback chain resilience work, Grok-4.20-reasoning:free was added as an OpenRouter fallback provider in `/home/successbrian/.hermes/profiles/altair/config.yaml`. This provides an additional layer beyond the existing kilocode fallbacks.

**Verification Process:**
1. Confirmed DeepSeek API key authentication failure (not balance issue)
2. Verified fallback chain activates: DeepSeek (invalid) → kilocode (free models) → OpenRouter Grok
3. Tested gateway recovery after configuration update
4. Monitored agent processes to confirm fallback routing is operational

This enhancement implements the user's request to ensure LLM calls to DeepSeek that fail due to API issues have fallbacks to Kilo Code Gateway, Grok, and other providers.

### LLM Failure Auto-Fixer: Verify Mode (Sep 4, 2026)

When the ecosystem is already on fallbacks and no new drift is present, run in **verify mode** instead of fix mode.

**Verify Mode flow:**
Monitor → Confirm DeepSeek status → Verify fallback chain working → Scan cron drift across all profiles → Check no new drift since last fix → Log → [SILENT] if nothing new

**Fix Mode flow:** (degraded state)
Monitor → Detect failures → Research free fallbacks → Select best (local/no-key first) → Update config → Pin drifted cron jobs → Restart services → Verify → Log → Report to Brian if successful

## Standing-Order Failures (Do Not Re-Escalate)

Some LLM provider failures are expected standing state, not new incidents requiring Brian intervention.

- **DeepSeek auth_failed**: Key invalid since Sep 2, 2026. Standing order: manual rotation at platform.deepseek.com/account (InstantlyClaw.com account). CloudFront blocks automated checks.
- **Balance negative / below kill-switch**: `is_available=false` is a confirmed hard stop. Automated top-up blocked. Manual platform top-up only.
- **Rule**: Log standing-state confirmation and move on. Do not re-escalate to Brian. Ensure fallback chain is configured and working.

## jobs.json Structure Note

`jobs.json` is `{jobs: [...], updated_at: ...}`. Always iterate `data.get('jobs', [])` — the top-level object is NOT a list. Iterating it as a flat list causes `AttributeError: 'list' object has no attribute 'get'`.

## Cross-Profile Drift Verification

After pinning drifted jobs in one profile, scan ALL fleet profiles for remaining drift. Phase 2 (Sep 4 2026) verified across 24 profiles. Any job with `last_error` containing "config drifted" or `model_snapshot`/`provider_snapshot` containing "deepseek" or "minimax" is still drifted.

## Non-LLM Findings Are Out of Scope

During LLM monitoring runs, adjacent infrastructure failures may surface (gateway down due to missing tokens, script-not-found errors, Python runtime errors like `cannot schedule new futures after interpreter shutdown`). These are NOT LLM provider failures. Report them as findings, do not act on them with this skill's fix workflow.

### 8. Routing probe silently reports local models as "down" (Sep 30, 2026)

**Symptom:** `tools/model_tiers.py --route easy` returns `none_available` even though Penny and the Sonic workhorse (qwen-a3b, :11439) are running on localhost.

**Cause:** `_remote_port_open(port)` shelled out to a deleted `kssh` binary (stale "models live on a remote k11-alpha" assumption); the swallowed exception made the local tiers always read `available: false`.

**Fix:** probe 127.0.0.1 directly (`socket.create_connection(("127.0.0.1", port), timeout=3)`). A swallowed exception in a port probe is a *silent routing outage* — always verify the probe reaches the models (`ss -ltnp`) before trusting availability flags. Full local-fleet map + the `model_tiers.py` decision point: `references/k11-alpha-local-model-fleet.md`.

## References

- `references/k11-alpha-local-model-fleet.md` — K11-ALPHA local serving (Penny/Morpheus/Sonic) + `tools/model_tiers.py` decision point + the silent-probe pitfall + config↔SOUL drift notes
- `references/k11-780m-benchmarks.md` — K11 + Radeon 780M inference benchmarks, Ollama API patterns
 - `references/deepseek-fallback-enhancement-sep2026.md` — Enhanced DeepSeek failure detection and Kilocode free fallback system with OpenRouter Grok addition
- `references/kilo-gateway-observations.md` — Observed provider behavior, instability patterns
- `references/fallback-chain-design.md` — Principles and examples
- `references/dealsdesk-model-tiers.md` — DealsDesk model tier routing: penny→q8→g12→d32→d70 escalation chain, per-agent assignments, workload type mapping
- `references/k12-penny-cluster.md` — K12 hardware specs, BIOS VRAM configuration, penny density per machine, cluster architecture
- `references/llm-failure-auto-fixer-verify-mode-sep2026.md` — Verify mode decision criteria, jobs.json structure note, non-LLM findings out of scope

## Scripts

- `scripts/verify-fallback-chain.py` — Test fallback chain latency and success rates
- `scripts/token-accounting-report.py` — Generate monthly cost allocation report
- `scripts/check-provider-health.py` — Monitor gateway provider status
- `scripts/model-health-check.py` — Daily free model health check (15 models, 4 status types). Reads API key from Hermes config.yaml, writes JSON to `/home/agents/workspace/config/model-health.json`. Cron: `694aca41f472` every 6hrs.
- `scripts/model-health-check.py` — Daily free model health check (15 models, 4 status types). Reads API key from Hermes config.yaml, writes JSON to `/home/agents/workspace/config/model-health.json`. Cron: `694aca41f472` every 6hrs.

## Related Skills

- `mlops/inference/llm-inference-hardware-selection` — Hardware for local fallbacks
- `mlops/inference/serving-llms-vllm` — Local vLLM as ultimate fallback
- `devops/infrastructure-planning` — Budget planning for paid tiers
- `devops/ecosystem-orchestration` — Communication layer email batching