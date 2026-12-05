---
name: gpu-vram-requirements
category: devops
description: GPU VRAM requirements reference for Unsloth fine-tuning across model sizes, quantization methods, and LoRA configurations
tags:
  - gpu
  - vram
  - unsloth
  - qlora
  - lora
  - fine-tuning
  - hardware-planning
related_skills:
  - llm-training-pipeline
  - hardware-deployment-patterns
  - infrastructure-planning
---

# GPU VRAM Requirements for Unsloth Fine-Tuning

Reference skill for GPU VRAM requirements across model sizes, quantization methods, and LoRA configurations. Compiled from Unsloth official documentation and 2025-2026 research.

## Quick Reference Table

| Model Params | QLoRA (4-bit) | LoRA (16-bit) | Full Fine-tune |
|--------------|---------------|---------------|----------------|
| 7B-8B        | 5-6 GB        | 19-22 GB      | ~76-88 GB      |
| 11B-14B      | 7.5-8.5 GB    | 29-33 GB      | ~116-132 GB    |
| 27B-32B      | 22-26 GB      | 64-76 GB      | ~256-304 GB    |
| 70B          | 41 GB         | 164 GB        | ~656 GB        |

*Add 2-4GB headroom. Source: Unsloth official docs.*

## Tesla M40 24GB — Inference-Only Card

Maxwell architecture (2015). 288 GB/s memory bandwidth. **No tensor cores, no FP16 acceleration, no INT8.** GGUF inference only.

| Model | Quant | VRAM | Realistic tok/s |
|-------|-------|------|:---:|
| Penny (Qwen 2.5 7B) | Q6 | ~6-7GB | 15-20 |
| Morpheus (Qwen 2.5 14B) | Q6 | ~10GB | 8-12 |
| Gemma4 (Gemma 4 12B) | Q8 | ~12-13GB | 6-10 |
| Gemma 4 26B MoE | Q8 | ~26GB | 8-12 (26B total, 4B active. 2 M40s) |
| Gemma 4 26B MoE | FP16 | ~52GB | 5-8 (2 M40s GPU-only, 32K) |
| Gemma 4 26B MoE | FP16 | ~92GB | 2-4 (2 M40s + DDR3, 128K) |
| Gemma 4 31B | Q8 | ~31GB | 6-10 (2 M40s, same board) |
| Gemma 4 31B | FP16 | ~62-66GB | 1-3 (4 M40s, 2 boards with 1GbE) |

**Gemma 4 26B MoE — Abliterated (huihui-ai on HuggingFace):** Uncensored, refusal vectors removed. ~17K downloads. Use for SBOS intelligence pipeline — no safety refusals on people analysis/enrichment/scraping. GGUF available.

**M40 is a capacity play, not speed.** 2 M40s per X79 board. PCIe between GPUs on same board is fast. Cross-board over 1GbE drops to 1-3 tok/s. The RTX 3060 12GB is 3-5x faster for models that fit in 12GB.

## Gemma 4 Official Variants (confirmed Apr 2026, updated Jul 30)

| Variant | Type | Context | Notes |
|---------|------|---------|-------|
| E2B | Effective 2B | 128K | Multimodal + native audio |
| E4B | Effective 4B | 128K | Multimodal + native audio |
| 12B | Dense | 128K | Unified multimodal, released Jun 2026 |
| 26B | MoE (A4B) | 128K | Mixture of Experts, 4B active per token. Coder-capable. ~16-18GB Q6. 10-15 tok/s on M40. |
| **31B** | **Dense** | **128K (256K larger)** | **#3 Arena leaderboard. Apache 2.0. No audio. FP16 priority — Brian demands it.** |

⚠️ **PITFALL:** Gemma 3 had a 31B variant capped at 32K context. Gemma 4 31B supports 128K-256K. Do not use the old 32K figure — that was Gemma 3, not Gemma 4.

## Gemma 4 31B FP16 Deployment Matrix (8× M40, 4× X79, Jul 30 2026)

Two M40s per X79 board (2× x16 slots). 1GbE private network interconnect. All configs FP16 only.

| Mode | Boards | GPUs | DDR3 RAM | Context | Total Mem | Est. Speed | Use When |
|------|:---:|:---:|:---:|--------|-----------|:---:|------|
| **Fallback** | 1 | 2 | 64GB | 32K | 48G VRAM + 64G RAM | 0.5-2 t/s | Other boards busy |
| **Fast** | 2 | 4 | 0 | 32K | 96G VRAM | 1-3 t/s | Quality — GPU-only |
| **Deep** | 2 | 4 | 128GB | 128K | 96G VRAM + 128G RAM | 0.5-1.5 t/s | Long context needs |
| **Max** | 2 | 4 | 128GB | 256K | 96G VRAM + 128G RAM | 0.3-1 t/s | Max context window |

KV cache dominates at high context (GQA, FP16):
- 32K: ~12GB KV → 74GB total → fits 4 M40s GPU-only
- 128K: ~50GB KV → 112GB total → DDR3 mandatory for KV cache
- 256K: ~100GB KV → 162GB total → DDR3 mandatory, slowest

Single-board always needs DDR3 — 48GB VRAM cannot hold 62GB weights alone. All 2-board configs leave 2 boards (4 GPUs) free for Penny/Morpheus. Triple/quad-board overkill — no benefit over 2+RAM at these speeds.

## Current Ecosystem Hardware Constraints

- **4x RTX 3060 12GB** (no NVLink) → Only QLoRA 4-bit on ≤11B models
- **4x X79 boards + 8x M40 24GB (incoming, 1 arrived)** → 192GB total VRAM. Owned inference fleet.
- **Need ≥24GB VRAM GPU** for QLoRA on 14B models with r=32
- **Need ≥48GB VRAM** for LoRA 16-bit on 14B models

## ⚠️ PITFALL — MoE VRAM Math Is Different From Dense Models

MoE (Mixture of Experts) models like Qwen 3.6-35B-A3B have a large total parameter count but only a small number of active parameters per token. **VRAM must hold ALL expert weights, not just the active ones.**

| Model | Total Params | Active Params | Q4 VRAM | Q6 VRAM | Fits 16GB? | Fits 24GB? |
|-------|-------------|---------------|---------|---------|-------------|-------------|
| Qwen 3.6-35B-A3B | 35B | 3B | ~17.5GB | ~26GB | ❌ No | ❌ No |
| Qwen 3.6-27B | 27B | 27B | ~16GB | ~20GB | ❌ No (Q4 tight) | ✅ Yes |
| Qwen 2.5 14B (dense) | 14B | 14B | ~10GB | ~14GB | ✅ Yes | ✅ Yes |
| Qwen 2.5 7B (dense) | 7B | 7B | ~5GB | ~8GB | ✅ Easy | ✅ Easy |

**Rule:** For MoE models, use total parameter count for VRAM estimation, NOT active parameter count. Qwen 3.6-35B-A3B Q6 needs ~26GB — it does NOT fit in 16GB despite only 3B active parameters.

**For intelligence discovery on 16GB:** Use Qwen 2.5 14B Q6 (~14GB) — a dense model that fits comfortably.
**For intelligence discovery on 24GB:** Use Qwen 3.6-27B Q6 (~20GB) — newer model, better reasoning.

**Do NOT use Qwen 3.6-35B-A3B Q6 on 16GB** — it needs ~26GB VRAM. The 3B active parameters are misleading for VRAM estimation.

## Intelligence Discovery Model Selection

Penny-Intelligence (deep discovery / accidental intelligence) is a separate task from extraction.
It needs a model that can cross-reference entities, discover unexpected connections, and flag anomalies.

| Target VRAM | Recommended Model | Quantization | Why |
|-------------|-------------------|--------------|-----|
| 16GB | Qwen 2.5 14B | Q6 | Dense model, fits comfortably, good reasoning |
| 24GB | Qwen 3.6-27B | Q6 | Newer model, better reasoning, fits with headroom |
| 24GB | Qwen 3.6-35B-A3B | Q4 | MoE, 3B active, fits at Q4 only |

**Do NOT use Qwen 3.6-35B-A3B Q6 on 16GB** — it needs ~26GB VRAM. The 3B active parameters are misleading for VRAM estimation.

### Morpheus Feedback Loop — Intelligence Discovery Pipeline

**Architecture:** Penny extracts → Morpheus discovers → Morpheus generates SearXNG queries → new results feed back → loop until steady state.

This is a two-model feedback pipeline where the intelligence model (Morpheus) doesn't just analyze — it generates new search queries based on what it discovers, creating a self-reinforcing discovery loop.

#### Pipeline Flow

```
Stage 1: Penny (extraction)
  Reads 40 pages → extracts names, businesses, roles
  Chunks relevant 8K context → passes to Morpheus

Stage 2: Morpheus (intelligence discovery)
  Analyzes 8K chunks → finds hidden connections
  Flags accidental intelligence
  Generates new SearXNG search phrases
  Output: enriched entities + new queries

Stage 3: SearXNG re-search
  New queries from Morpheus enter pipeline.searxng_query_queue
  Top 40 results → Penny extracts again
  Results feed back to Morpheus

Loop until: no new queries generated (steady state)
```

#### Key Design Decisions

- **Penny handles extraction** (fast, broad, batch mode)
- **Morpheus handles discovery** (slower, deeper, cross-referencing)
- **Morpheus generates queries** — it decides what's worth searching for
- **8K context chunks** — Morpheus runs on 16GB VRAM (K11 Alpha), 8K context fits comfortably
- **Feedback loop terminates** when Morpheus generates no new queries

## Official SBOS Model Fleet (Jul 30, 2026)

Four models, no tweeners. Full catalog tracked in `dealsdesk_inventory.db` → `system_library_*` tables.

| Model | Base | Size | Config | Speed (M40) | Role |
|-------|------|------|--------|:---:|------|
| **Penny** | Qwen 2.5 7B | 7B | Q6, ~10GB | 15-20 t/s | Extraction |
| **Morpheus** | Qwen 2.5 14B | 14B | Q6, ~16GB | 8-12 t/s | Intelligence discovery |
| **Gemma4-12B** | Gemma 4 12B | 12B | Q8, ~17GB | 6-10 t/s | Multimodal (vision/audio) |
| **Gemma4-31B** | Gemma 4 31B | 31B | FP16, ~74GB | 1-3 t/s | Deep reasoning |

Each of the first three fits on a single M40 (24GB). Gemma4-31B FP16 requires 2-4 M40s depending on context. See Gemma4-31B Deployment Matrix below.

**NOT in official fleet:** Qwen 3.6-27B (removed — tweener, Brian killed it). Qwen 3.6-35B-A3B (MoE, not owned, not official).

### M40 Fleet Hardware

4× X79 boards, 8× Tesla M40 24GB. 2 M40s per board (2× x16 slots). 1GbE private network interconnect. 64GB DDR3 per board.

**System library:** `dealsdesk_inventory.db` tables `system_library_models`, `system_library_configs`, `system_library_deployments` — tracks every model, config, and deployment profile with VRAM, speed, and fleet impact.

**Penny ↔ Morpheus Ratio:** 1:1 — Penny produces ~2-3 chunks per cycle, Morpheus analyzes 2-3 chunks per cycle in the same time. Scale both together.

**Gemma4 (Gemma 4 12B Q8):** Multimodal any-to-any model on K11 Alpha (RX 780M, 16GB). 16K context window. Handles vision (image analysis, screenshots), audio (transcription, voice processing), and translation (multilingual). Q8 quantization at ~13GB VRAM with ~3GB for KV cache.

#### Morpheus VRAM Constraints

- Morpheus (Qwen 2.5 14B Q6) fits on one M40 (~16GB with 32K context)
- Gemma4-31B FP16 is deep reasoning tier — separate from Morpheus pipeline
- Penny and Morpheus can run on the same X79 board (2 M40s) for zero-latency handoff
- Gemma4-12B competes for VRAM on shared hardware — time-share or dedicate a GPU

#### Pitfall: Morpheus Needs Chunked Input

Morpheus cannot process full 40-page extractions at once on 16GB VRAM. Penny must chunk the extracted data into 8K-context pieces before passing to Morpheus. Each chunk should contain:
- The extracted entity (name/business)
- The surrounding 8K context from the source page
- Any previously discovered connections

**Do NOT pass full 40-page extractions to Morpheus** — it will OOM on 16GB VRAM.

#### Pitfall: Feedback Loop Can Run Forever

The Morpheus → SearXNG → Penny → Morpheus loop has no natural termination. Implement a stopping condition:
- Max iterations (e.g., 5 loops)
- No new queries generated by Morpheus
- SearXNG returns diminishing results (< 5 new entities per loop)
- Time budget exceeded

**Always set a max iteration count** — the loop will not stop itself.

#### Penny Workflow

- **Mode:** Batch processing, prompt/clear/prompt/clear
- **Context:** 32K tokens, but cleared between runs (KV cache resets each cycle)
- **VRAM per run:** ~7-8.5GB (model weights + small KV cache overhead)
- **Throughput:** One instance per RTX 3060 12GB

## Penny (Qwen 2.5 7B Q6) — RTX 3060 12GB

| Component | VRAM |
|-----------|------|
| Model weights (Q6, 7B) | ~6-7 GB |
| KV cache (batch mode, cleared between runs) | ~0.5-1 GB |
| CUDA overhead | ~0.5 GB |
| **Total per instance** | **~7-8.5 GB** |
| **Headroom on 12GB** | **~3-4 GB** |

**Penny workload pattern:** Batch extraction, prompt/clear/prompt/clear. KV cache resets each cycle. One instance per RTX 3060 12GB.

**Scaling:** 8 Penny instances need 8x RTX 3060 (96GB total) or fewer larger GPUs (RTX 4090 24GB, RTX A6000 48GB).

## Minimum VRAM Rule

**12GB minimum VRAM for any GPU in the ecosystem.** Never suggest 8GB GPUs. The RTX 3060 12GB is the baseline GPU for Node Echo (X11SSL-F).

## PCIe Compatibility

- **PCIe 3.0 slots** (X11SSL-F): Use PCIe 3.0 GPUs or PCIe 4.0 GPUs (backward compatible, run at PCIe 3.0 speeds)
- **PCIe 4.0 slots** (EPYC 7xx3): Use PCIe 4.0 GPUs for full bandwidth
- **GPU selection rule:** Match PCIe generation to the slot, but PCIe 4.0 GPUs work in PCIe 3.0 slots (just at reduced speeds)

## LoRA Rank Guidance

| Rank | VRAM Impact | Best For |
|------|-------------|----------|
| r=16 | Baseline | Fast fine-tunes, simple tasks |
| r=32 | +15-20% | Complex domains (recommended) |
| r=64 | +30-40% | Diminishing returns |

Unsloth recommends r=16 or r=32, alpha = r or 2*r.

## References

- `references/gpu-vram-requirements.md` — full model comparison table, quantization analysis, hardware recommendations
- `references/gemma4-31b-deployment.md` — Gemma 4 31B deployment details
- `references/gemma4-26b-moe-deployment.md` — Gemma 4 26B MoE full deployment matrix (abliterated, FP16, 128K)
- `references/m40-capabilities.md` — Tesla M40 capabilities and benchmarks