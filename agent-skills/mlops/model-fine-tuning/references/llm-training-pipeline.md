---
name: llm-training-pipeline
description: Master reference for the Gemma 4 12B fine-tuning architecture — data sources, extraction patterns, hardware roadmap. Now includes GPU VRAM requirements for model/quantization selection.
tags: [training, gpu, unsloth, qlora, lora, fine-tuning]
---

# LLM Training Pipeline — Master Reference

## Overview

Master reference for the Gemma 4 12B fine-tuning architecture — data sources, extraction patterns, hardware roadmap. Now includes GPU VRAM requirements for model/quantization selection.

## Training Performance (MEASURED on K11-Alpha, Ryzen 9 8945HS, 96GB DDR5)

| Parameter | max_length=4096 | max_length=2048 |
|-----------|-----------------|-----------------|
| Step time | 435s → balloons to 30min+ | ~11 min |
| RAM usage | Thrashing (swaps) | ~28GB stable |
| 3-epoch total | 27+ days (degrading) | ~17 days |

**Thrashing pattern**: Step 1 fast, step 2 balloons to 27+ min. RAM fills, system swaps. Fix: max_length≤2048.

## CPU QLoRA Settings (Gemma 4 12B on Alpha)

max_length=2048, r=16, batch=1, grad_accum=4, bf16=False, use_cpu=True

## DB Progress Callback (MANDATORY)

db_log_start/completed/failed + DBCallback(TrainerCallback). atexit.register for crash detection.

## Critical Pitfalls

1. **stdout pipe deadlock**: Always redirect to file, never unread pipe
2. **tqdm carriage returns**: Use cat -v + tr '\r' '\n' to read progress
3. **Background notification**: Shell exits != training exits. Verify with ps.
4. **max_length=4096 kills training** on K11-Alpha

## Penny/Morpheus Architecture (Jul 27, 2026) — FINAL

### Model Names
- **Penny** = Qwen 2.5 7B Q6 (extraction)
- **Morpheus** = Qwen 2.5 14B Q6 (intelligence discovery)
- Named after The Matrix characters (not Oracle, not Nemo)

### Hardware Allocation (FINAL)

| Machine | GPU | VRAM/UMA | Model | Task |
|---------|-----|----------|-------|------|
| Node Echo | RTX 3060 | 12GB | Penny (Qwen 2.5 7B Q6) | Extraction |
| K11 Alpha | RX 780M | 16GB | Morpheus (Qwen 2.5 14B Q6) | Intelligence discovery |
| K11 Alpha | RX 780M | 16GB | Gemma4 (Gemma 4 12B Q8) | Vision, audio, translation |
| EVO-X1 | Radeon 8060S | 64GB UMA | Qwen 3.6-35B-A3B Q6/Q8 | Advanced discovery |

**Gemma4 (Gemma 4 12B Q8):** Multimodal any-to-any model for vision (image analysis, screenshots), audio (transcription, voice processing), and translation (multilingual). 16K context window on 16GB VRAM. NOT for intelligence discovery — that's Morpheus's role.

### Throughput Model

| Model | Hardware | Speed | Input | Output per Cycle |
|-------|----------|-------|-------|------------------|
| Penny (Qwen 2.5 7B Q6) | RTX 3060 12GB | ~30-50 tok/s | 40 pages (bulk) | Extracted names, businesses, roles |
| Morpheus (Qwen 2.5 14B Q6) | RX 780M 16GB | ~15-25 tok/s | 8K chunks (concentrated) | Discovery flags + SearXNG queries |

**Ratio:** Penny reads 40 pages in the time Morpheus analyzes 2-3 chunks.

### Scaling Model

Multiple Penny instances scale horizontally across GPUs. Each instance scrapes 40 pages per batch continuously.

| GPUs | Penny Instances | Pages per Cycle | Cycles/day (est.) | Total Pages/Day |
|------|-----------------|-----------------|-------------------|-----------------|
| 1 | 1 | 40 | ~200 | 8,000 |
| 4 | 4 | 40 | ~200 | 32,000 |
| 8 | 8 | 40 | ~200 | 64,000 |
| 16 | 16 | 40 | ~200 | 128,000 |

**Penny ↔ Morpheus Ratio:** 1:1 — enough Morpheus to support every Penny instance. No bottleneck, no idle cycles.

### Penny/Morpheus Combo — Real Work Applications

| Task | How It Works | Output |
|------|-------------|--------|
| Lead Generation | Penny scrapes → extracts → Morpheus finds similar audiences | Qualified leads for pipelines |
| Market Research | Penny extracts industry data → Morpheus analyzes trends | Market intelligence reports |
| Competitive Intelligence | Penny scrapes competitor sites → Morpheus analyzes strategies | Competitor analysis briefs |
| SEO Research | Penny extracts keywords → Morpheus finds gaps | SEO opportunity list |
| Geographic Expansion | Penny extracts location data → Morpheus finds patterns | New market opportunities |
| Partnership Discovery | Penny finds businesses → Morpheus finds complementary ones | Partnership leads |
| Hiring Intelligence | Penny scrapes job postings → Morpheus finds hiring companies | Target companies |
| Technology Adoption | Penny finds companies using specific tech → Morpheus finds similar | Tech-qualified leads |
| Funding Intelligence | Penny finds companies raising money → Morpheus finds similar | Investment-qualified leads |
| Event Discovery | Penny scrapes events → Morpheus finds relevant ones | Event opportunities |

### Gemma 4 12B — Vision/Audio/Translation (NOT Intelligence Discovery)

Gemma 4 12B Q8 is a multimodal any-to-any model for vision, audio, and translation tasks on 16GB VRAM. It is NOT a replacement for Morpheus in intelligence discovery.

| Quantization | Model Size | Fits 16GB? | VRAM Left | Est. Context | Use Case |
|-------------|-----------|-------------|-----------|--------------|----------|
| Q4_0 | ~6.5GB | ✅ Easy | ~9.5GB | ~64K | Vision/audio baseline |
| Q4_K_M | ~7.5GB | ✅ Yes | ~8.5GB | ~48K | Vision/audio balanced |
| Q5_K_M | ~9GB | ✅ Yes | ~7GB | ~32K | Vision/audio quality |
| **Q6_K** | **~10.5GB** | ✅ Yes | **~5.5GB** | **~24K** | **Vision/audio max quality** |
| **Q8_0** | **~13GB** | ✅ Tight | **~3GB** | **~16K** | **Vision max quality (16K context)** |

**Q8_0** gives best quality with 16K context for vision tasks. **Q6_K** is the sweet spot for balanced quality with 24K context.

**Do NOT use Gemma 4 for intelligence discovery** — Morpheus (Qwen 2.5 14B Q6) handles that on the same K11 Alpha hardware.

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

### ⚠️ PITFALL — MoE VRAM Math Is Different From Dense Models

MoE (Mixture of Experts) models like Qwen 3.6-35B-A3B have a large total parameter count but only a small number of active parameters per token. **VRAM must hold ALL expert weights, not just the active ones.**

| Model | Total Params | Active Params | Q4 VRAM | Q6 VRAM | Fits 16GB? | Fits 24GB? |
|-------|-------------|---------------|---------|---------|-------------|-------------|
| Qwen 3.6-35B-A3B | 35B | 3B | ~17.5GB | ~26GB | ❌ No | ❌ No |
| Qwen 3.6-27B | 27B | 27B | ~16GB | ~20GB | ❌ No (Q4 tight) | ✅ Yes |
| Qwen 2.5 14B (dense) | 13B | 13B | ~10GB | ~14GB | ✅ Yes | ✅ Yes |
| Qwen 2.5 7B (dense) | 7B | 7B | ~5GB | ~8GB | ✅ Easy | ✅ Easy |

**Rule:** For MoE models, use total parameter count for VRAM estimation, NOT active parameter count. Qwen 3.6-35B-A3B Q6 needs ~26GB — it does NOT fit in 16GB despite only 3B active parameters.

**For intelligence discovery on 16GB:** Use Qwen 2.5 14B Q6 (~14GB) — a dense model that fits comfortably.
**For intelligence discovery on 24GB:** Use Qwen 3.6-27B Q6 (~20GB) — newer model, better reasoning.

### Intelligence Discovery Model Selection

Penny-Intelligence (deep discovery / accidental intelligence) is a separate task from extraction.
It needs a model that can cross-reference entities, discover unexpected connections, and flag anomalies.

| Target VRAM | Recommended Model | Quantization | Why |
|-------------|-------------------|--------------|-----|
| 16GB | Qwen 2.5 14B | Q6 | Dense model, fits comfortably, good reasoning |
| 24GB | Qwen 3.6-27B | Q6 | Newer model, better reasoning, fits with headroom |
| 24GB | Qwen 3.6-35B-A3B | Q4 | MoE, 3B active, fits at Q4 only |

**Do NOT use Qwen 3.6-35B-A3B Q6 on 16GB** — it needs ~26GB VRAM. The 3B active parameters are misleading for VRAM estimation.

## GPU VRAM Requirements Reference

See `references/gpu-vram-requirements.md` in the **gpu-vram-requirements** skill for:
- Official Unsloth VRAM table (4-bit QLoRA vs 16-bit LoRA vs full fine-tune)
- Model options: Qwen 3 14B, Gemma 5 12B/27B, Llama 4 8B/70B
- Quantization method comparison
- LoRA rank impact (r=16 vs r=32 vs r=64)
- Hardware constraints for current fleet (4x RTX 3060 12GB, no NVLink)
- Recommended next training configs by priority

### QLoRA Training Plan (Jul 27, 2026)

See `references/qlora-training-plan.md` for the full Penny/Morpheus/Gemma4 QLoRA training plan including adapter architecture, hardware allocation, training data inventory, throughput model, scaling model, and recurring review tasks.

## Colab T4 Pitfalls (ALL hit Jun 17, 2026)

1. transformers 5.0.0 missing qwen3_5 — upgrade to 5.12.1
2. Disk full from prior 27B download — rm -rf cache
3. File upload path: /content/ not /content/sample_data/
4. Markdown fences cause IndentationError — raw code in Code cell
5. Ports: 8888/8889=SearXNG, use 9090 free
6. Credit check: direct api.deepseek.com/v1/balance, not LiteLLM proxy
7. T4 OOM on 27B — swap to Qwen 3.5-9B
8. Gamma Pilot: communicator not fixer. Only fixes MG/MA1/MA2.
9. OpenClaw model swap: /home/node/.openclaw/agents/[name]/agent/models.json

## Training Packages (Jun 17, 2026)

| Brain | Examples |
|-------|----------|
| Altair Qwen Coder | 3,339 |
| Meghan-CEO | 1,775 |
| Lyra Fixer | 647 |
| Gamma Pilot | 228 |
| Scraper Specialist | 1,966 |

All Qwen 3.5-9B on free T4. 27B needs Pro L4/A100.

## Lead Pipeline Flow

Scouts(SearXNG) → oliabo_leads → Vera enricher(SearXNG+regex, no credits) → people_unified
MSV fails 3x → N8N → Vera fallback (holehe/maigret)
N8N on Zero (SSH from Gamma: root@100.118.196.66)
Gamma: CPU workers + local Ollama inference. Alpha: permanent storage.

## Gamma Pilot

Communicator. Fixes only MG/MA1/MA2. Boot: self→MA1→MA2→MG→announce.
Snapshot every 15min to llm_trainer.altair.gamma_snapshots.
MA1/MA2 backup librarian if both dead.