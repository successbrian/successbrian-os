---
name: penny-morpheus-pipeline
description: QLoRA training pipeline for Penny (Qwen 2.5 7B Q6) and Morpheus (Qwen 2.5 14B Q6) — model tiers, hardware allocation, adapter architecture, throughput modeling, scaling strategy, and CPU inference fallback.
---

# Penny/Morpheus QLoRA Training Pipeline

## Overview

Class-level skill for setting up and managing the Penny/Morpheus QLoRA training pipeline — multiple specialized adapters running on a tiered hardware architecture.

## Architecture

### Model Tiers

| Tier | Model | Hardware | VRAM/UMA | Task |
|------|-------|----------|----------|------|
| Entry | Penny (Qwen 2.5 7B Q6) | RTX 3060 12GB | 12GB | Text extraction |
| Standard | Morpheus (Qwen 2.5 14B Q6) | RX 780M 16GB | 16GB | Intelligence discovery |
| Standard | Gemma4 (Gemma 4 12B Q8) | RX 780M 16GB | 16GB | Vision, audio, translation |
| High Scale (GPU) | Qwen 3.6-35B-A3B Q6/Q8 | EVO-X1 Radeon 8060S | 64GB UMA | Advanced discovery |
| High Scale (CPU) | Qwen 3.6-35B-A3B Q4/Q6 | GMKtec K11/K12 64GB RAM | 64GB RAM | Advanced discovery (overflow) |
| Production | Shakespeare (llama3.3:70b-instruct-q4_K_M) | x86 server, 50GB+ RAM | 50GB+ | Content writing, Substack posts, email sequences, FlexiFunnels copy |

### Penny ↔ Morpheus Ratio

1 Penny instance : 1 Morpheus instance

- Penny produces ~2-3 chunks per cycle
- Morpheus analyzes 2-3 chunks per cycle in the same time
- 1:1 ratio keeps the pipeline balanced
- Scale both together to maintain throughput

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

**Compounding loop:** More Penny instances → more scraping → more data for Morpheus → more SearXNG queries → better queries → better scrapes → more discovery.

### CPU Inference Strategy

GMKtec K11/K12 (or similar DDR5 mini PCs) can use CPU inference to help catch up in any area that has a bottleneck. CPU inference is slower than GPU but adequate for batch processing — especially for MoE models like Qwen 3.6-35B-A3B where only 3B of 35B parameters are active per token.

**When to use CPU inference:**
- Batch discovery tasks (not real-time)
- Overflow when GPU capacity is saturated
- Cost-effective scaling (mini PCs at ~$1,229 vs EVO-X1 at $1,399.99)
- Background processing of queued discovery tasks

## Hardware Allocation

### EVO-X1 (High Scale GPU)
- Radeon 8060S, 64GB UMA
- Cost: ~$1,399.99
- Runs Qwen 3.6-35B-A3B Q6/Q8

### GMKtec K12 (Budget High Scale CPU)
- Ryzen 7 H255, Radeon 780M, OCuLink, 2x2.5GbE, dual DDR5 up to 64GB
- Cost: ~$250 barebone
- Runs Qwen 3.6-35B-A3B Q4/Q6 on CPU

### FIREBAT MN56 (Alternative High Scale)
- Ryzen 8745HS (Zen 4), Radeon 780M, OCuLink, 2x2.5GbE, dual DDR5 up to 64GB
- Cost: ~$275 barebone
- Newer CPU than K12, better for CPU inference

## Adapter Architecture

### Penny Adapters (on Qwen 2.5 7B Q6)
| Adapter | Task | Priority |
|---------|------|----------|
| Penny-Scraper | Extract names/businesses from web pages | 1 |
| Penny-Social | Extract handles/connections from profiles | 2 |
| Penny-Scoring | Score leads for pipeline placement | 3 |
| Penny-Hotspot | Geographic lead concentration analysis | 4 |
| Penny-Intelligence | Deep discovery / accidental intelligence | 5 |
| Penny-SEO | SEO research, keyword analysis, competitor SEO | 6 |
| Penny-Market | Market research, trends, industry analysis | 7 |
| Penny-Enrich | Lead enrichment — find more details about extracted leads | 8 |
| Penny-Competitor | Competitor analysis — websites, strategies, positioning | 9 |
| Penny-Geo | Geographic analysis — location patterns, concentrations | 10 |

### Morpheus Adapters (on Qwen 2.5 14B Q6)
| Adapter | Rank | Alpha | Dropout | Target Modules | Priority | Data Source |
|---------|------|-------|---------|----------------|----------|-------------|
| Morpheus-Intelligence | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | 1 | marketplace_listings (34K craigslist rows) |
| Morpheus-Market | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | 2 | grading_engine.py + sourcing_price_history |
| Morpheus-Enrich | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | 3 | model_provisioning_protocol.md + sourcing_suppliers (18 vendors) |
| Morpheus-SEO | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | 4 | dealsdesk_agent.py + ebay_client.py |
| Morpheus-Competitor | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | 5 | marketplace_listings grouped by source |
| Morpheus-Geo | 16 | 32 | 0.02 | q_proj, k_proj | 6 | Craigslist scraper patterns + supplier locations |

### QLoRA Training Configurations
| Parameter | Value | Notes |
|-----------|-------|-------|
| Base model | Qwen 2.5 14B Q6 | Morpheus |
| Quantization | 4-bit NF4 | QLoRA standard |
| Hardware | RX 780M 16GB VRAM | Max batch_size=1, seq_len≤2048 |
| Rank guide | r=64: complex tasks; r=32: standard; r=16: simple | Higher rank = more capacity but more VRAM |
| Alpha | Typically 2× rank | Scales LoRA update magnitude |
| Dropout | 0.02–0.05 | Lower for simpler tasks |
| Epochs | 3–5 | Validate on 10% held-out set |
| Save path | /home/dealsdesk/adapters/morpheus-{name}-qlora/ | Naming convention |

### Training Workflow
1. Gather training data from specified resource locations
2. Format as JSONL with input/output pairs matching the adapter task
3. Load base model (Qwen 2.5 14B Q6) with QLoRA 4-bit NF4 quantization
4. Configure LoRA with adapter rank, alpha, dropout, and target modules
5. Train for 3-5 epochs with batch_size=1, gradient_accumulation_steps=4
6. Validate on a held-out set (10% of training data)
7. Save adapter to /home/dealsdesk/adapters/ with naming convention: morpheus-{adapter_name}-qlora

### Gemma4 Adapters (on Gemma 4 12B Q8)
| Adapter | Task | Priority |
|---------|------|----------|
| Gemma-Vision | Image analysis, screenshot processing | 11 |
| Gemma-Audio | Audio transcription, audio analysis | 12 |
| Gemma-Translate | Language translation, multilingual processing | 13 |

### Qwen 3.6-35B-A3B Adapters (on EVO-X1 / CPU mini PC)
| Adapter | Task | Priority |
|---------|------|----------|
| Qwen36-DeepDiscovery | Deep multi-source intelligence synthesis | 14 |
| Qwen36-Strategy | Strategic analysis, long-horizon planning | 15 |
| Qwen36-KnowledgeGraph | Entity relationship mapping, knowledge graph construction | 16 |

## Penny → Morpheus → Shakespeare Pipeline

```
Stage 1: Penny (extraction)
  Reads 40 pages → extracts names, businesses, roles
  For each entity, pulls the relevant 8K chunk of context
  Output: structured JSON + context chunks

Stage 2: Morpheus (intelligence discovery)
  Receives 8K chunks from Penny
  Cross-references entities against known data
  Finds hidden connections, accidental intelligence
  Generates new SearXNG search phrases
  Output: enriched entity records + new queries

Stage 3: Shakespeare (content production)
  Receives enriched entity records + queries from Morpheus
  Writes publish-ready content: Substack posts, email sequences, FlexiFunnels copy
  Uses 24K context window for long-form article drafting
  Output: polished content ready for Substack / FlexiFunnels

Loop until: no new queries generated (steady state)
```

## VRAM Budget

### 16GB (RX 780M)
| Model | Quant | VRAM | Fits? |
|-------|-------|------|-------|
| Qwen 2.5 7B Q6 | Q6 | ~8GB | ✅ Easy |
| Qwen 2.5 14B Q6 | Q6 | ~11GB | ✅ Yes |
| Gemma 4 12B Q8 | Q8 | ~13GB | ✅ Tight |
| Qwen 3.6-35B-A3B Q4 | Q4 | ~17.5GB | ❌ No |

### 12GB (RTX 3060)
| Model | Quant | VRAM | Fits? |
|-------|-------|------|-------|
| Qwen 2.5 7B Q6 | Q6 | ~8GB | ✅ Fits |

### 64GB UMA (EVO-X1)
| Model | Quant | VRAM | Fits? |
|-------|-------|------|-------|
| Qwen 3.6-35B-A3B Q4 | Q4 | ~17.5GB | ✅ Easy |
| Qwen 3.6-35B-A3B Q6 | Q6 | ~26GB | ✅ Yes |
| Qwen 3.6-35B-A3B Q8 | Q8 | ~35GB | ✅ Yes |

### 50GB+ RAM (x86 Server — Shakespeare)
| Model | Quant | RAM | Fits? |
|-------|-------|-----|-------|
| llama3.3:70b-instruct-q4_K_M | Q4 | ~50GB | ✅ Yes (minimum 50GB) |
| llama3.3:70b-instruct-q8_0 | Q8 | ~65GB | ✅ Yes (requires 72GB+) |

**Note:** Shakespeare (llama3.3:70b Q4) needs 50GB RAM minimum. Use Q4_K_M for content writing — Q8_0 is unnecessary for publish-ready output and requires 72GB+ RAM.

## Pitfalls

- **Context window vs. VRAM trade-off:** Higher quantization (Q8) gives better quality but less context. For Morpheus on 16GB, Q6 gives ~24K context; Q8 gives ~16K. Choose based on task needs.
- **CPU inference is slower:** GMKtec K12/FIREBAT MN56 CPU inference is adequate for batch but not real-time. Use for overflow and background processing.
- **EVO-X1 vs mini PC:** EVO-X1 at $1,399.99 is GPU-accelerated and faster. Mini PCs at $250-275 are cheaper but CPU-only. Choose based on budget and throughput needs.
- **Don't confuse EVO-X1 ($1,399.99, 64GB UMA) with EVO-X2 ($3,499.99, 96GB UMA).**
- **Penny and Morpheus share the same base model family (Qwen 2.5) but different sizes.** Adapters are not cross-compatible between 7B and 14B.
- **Gemma4 is a separate base model** — its adapters (Vision, Audio, Translate) are not compatible with Qwen-based adapters.
- **Shakespeare (llama3.3:70b Q4_K_M) needs 50GB RAM minimum.** Do not attempt to run on a machine with less than 50GB RAM. Q4_K_M is the correct quantization for content writing — Q8_0 is unnecessary for publish-ready output and requires 72GB+ RAM.
- **Shakespeare runs on dedicated x86 hardware, not on K11-Alpha or RX 780M.** The 70B model's RAM requirements exceed what GPU-equipped workstations can provide.

## Verification

- Check VRAM availability before loading a model
- Verify GPU is recognized by `nvidia-smi` (NVIDIA) or `rocminfo` (AMD)
- Test inference with a small prompt before full training
- Monitor VRAM usage during training with `watch -n 1 nvidia-smi` or equivalent

## References

- `references/qlora-training-plan.md` — Detailed QLoRA training plan with hardware specs and scaling strategy
- `references/model-ecosystem-training.md` — Generic training document for all agents: model overview, QLoRA adapter configs, model routing, and key file locations (shared with the Agent Ecosystem workspace in AnythingLLM)