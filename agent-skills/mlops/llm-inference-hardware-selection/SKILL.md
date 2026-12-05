---
name: llm-inference-hardware-selection
description: "Hardware selection guide for local LLM inference - GPU VRAM requirements, unified memory, and cost-performance tradeoffs for Qwen/Mistral/Gemma models"
version: 1.0.0
author: Altair
tags: [mlops, hardware, inference, qwen, amd, intel]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM Inference Hardware Selection

## Model Memory Requirements (Updated July 2026)

### MoE Models (Mixture of Experts — game changers for local inference)
MoE models only activate a fraction of total parameters per token, making large models runnable on smaller hardware.

| Model | Total Params | Active Params | Q4 | Q8 | License | Notes |
|-------|-------------|---------------|-----|-----|---------|-------|
| **GLM 4.7 Flash** | 30B | 3.6B | ~19GB | ~25GB | MIT | SOTA coding/agent, Ollama ready |
| **GPT-OSS 20B** | 21B | 3.6B | ~15GB | ~22GB | Apache 2.0 | OpenAI's first open model since GPT-2 |
| Qwen 3 30B-A3B | 30B | 3B | ~18GB | ~24GB | Apache 2.0 | Strong general purpose |
| DeepSeek V3.5 16B | 16B | ~3B | ~12GB | ~16GB | MIT | #1 Open LLM Leaderboard sub-20B |

### KV-Cache RAM Estimation (compute it from config.json, don't guess)

When asked "how much RAM does model X at context Y take," pull the model's
`config.json` (HF raw: `https://huggingface.co/<id>/raw/main/config.json`) and
compute — the KV cache, not the weights, is what bites at long context.

Weights (dense): params × bytes-per-weight. bf16/fp16 = 2B per param, int8 = 1,
Q4 ≈ 0.5 (so a 4B model ≈ 8 GB bf16 / ~4 GB int8 / ~2.5 GB Q4).

KV cache per token per layer (bf16) = `2 (K+V) × num_key_value_heads × head_dim × 2 bytes`.
Full-context KV = that × `num_hidden_layers` × context_tokens.

Hybrid-attention models (e.g. Spark-X2.5) break this: they use 1 full-attention
layer + N sliding-window layers per block. Sliding-window layers only cache
`sliding_window` tokens (e.g. 512), NOT the full context. So at 1M context the
full-attention layers (~1/4 of the stack) dominate the KV cost, the rest is near
zero. Read `sliding_window` + the layer pattern from config.json before assuming
linear-in-context KV growth.

Rule of thumb for the "4B + 1M context" class: ~10 GB total with Q4 weights +
4-bit KV cache (KV quantization is the default in llama.cpp/vLLM for long
context); ~32-47 GB if run unquantized at full context. Dropping context to
32K collapses the KV cost to well under 1 GB.

Config fields that matter: `num_hidden_layers`, `num_attention_heads`,
`num_key_value_heads` (GQA), `head_dim`, `hidden_size`, `max_position_embeddings`,
`sliding_window`, `architectures` (tells you which attention pattern).

### Dense Models (all parameters active)
| Model | Total Params | Q4 | Q8 | Q6 | Notes |
|-------|-------------|-----|-----|-----|-------|
| Qwen 3.6 23B | 23B | ~12GB | ~20GB | ~14GB | Already in use on Bravo |
| **Qwen 2.5 7B** | 7B | ~4GB | ~8GB | ~6-7GB | **Penny scraping adapter base** — batch mode, prompt/clear/prompt/clear, 12GB minimum |

### Penny Workload Pattern (Critical)
Penny (Qwen 2.5 7B Q6) runs batch extraction on RTX 3060 12GB:
- **Mode:** prompt/clear/prompt/clear — KV cache resets each cycle
- **VRAM per instance:** ~7-8.5GB (6-7GB weights + 0.5-1GB KV cache + 0.5GB overhead)
- **Headroom:** ~3-4GB on 12GB GPU
- **Scaling:** 8 instances = 8x RTX 3060 (96GB total) or fewer larger GPUs
- **No long chat context** — batch extraction of names/businesses from 40 SearXNG results

**Penny is not a chat model.** It's a batch extraction engine. The secondary processor (intelligence discovery) runs after extraction to check for accidental ineligibility and surface unexpected connections.

## Colibrì — SSD-Streaming MoE (memory multitiering) — RAM floor no longer = model size

Colibrì (JustVugg/colibri) is a pure-C, zero-dependency MoE inference engine that
streams expert weights from NVMe SSD on demand, treating VRAM/RAM/NVMe as one
tiered hierarchy. It runs frontier MoE models (744B → 2.8T params) on consumer
hardware — a 744B model on 16GB min / 24GB comfortable RAM and no GPU. This
breaks the Q4/Q8 tables above, which assume the whole model fits in fast memory.

Key hardware facts (verified Sep 2026 against the live repo):
- RAM floor: 16GB min / 24GB "comfortable" for GLM-5.2/5.3 744B (README table).
  Repo example shows "resident 9.9 GB" int4 CPU streaming. Gemini's "25GB min"
  was WRONG — trust the README table, not Gemini's numbers.
- Storage: ~372GB for 744B int4-gs64 (REAP-pruned DeepSeek V4 Flash 150B = 85GB).
- GPU backends: CUDA + Metal + VULKAN (opt-in, `make glm VK=1`). Vulkan targets ANY
  Vulkan 1.2 GPU via Mesa/RADV — INCLUDING AMD iGPUs (Radeon 680M/780M) and cards
  ROCm dropped. Discrete cards need ReBAR; unified-memory APUs unaffected. Measured
  1.7-1.8 tok/s on RX 9070 (RDNA4); an iGPU's 12-16 CUs give far less. Degrades to
  CPU path on failure.
- Speed is a demo, not a production deep-research path — DeepSeek API + the
  agent fleet beat local 2 tok/s by a mile.

Full model roster (disk/RAM/build per family), install/run commands, the NVMe-wear
answer (read-only streamer, no TBW burn), GLM-5.2-vs-5.3, and the corrected
hardware-fit verdict (AOOSTAR 6850H = YES, 24GB comfortable) + VERIFIED Lumabri
P2P-swarm successor: see `references/colibri-moe-streaming-engine.md`.

## AMD MI50 32GB HBM2 — Best Bandwidth-Per-Dollar (Discovered Jul 2026)

The MI50 is a Vega 20 (2018, 7nm) datacenter GPU that has been invisible on the used market because nobody searches for AMD compute cards. Chinese secondary market: **~$180/card.**

### Why It Changes the Math

| Card | VRAM | Bandwidth | Price | $/GB Bandwidth |
|------|------|-----------|-------|----------------|
| **MI50** | **32GB** | **1,024 GB/s** | **~$180** | **$0.18** |
| M40 | 24GB | 288 GB/s | ~$125 | $0.43 |
| P40 | 24GB | 347 GB/s | ~$200 | $0.58 |
| P100 | 16GB | 732 GB/s | ~$175 | $0.24 |
| V100 32GB | 32GB | 900 GB/s | ~$500+ | $0.56 |

The MI50 has 3.6x the bandwidth of an M40 for ~44% more money. Token generation is bandwidth-bound, so 3.6x faster.

### The 48GB Cliff

No 40GB+ cards exist under $2,000 on the secondary market. A100 40GB = $2K+, A40/L40 48GB = $3.5K+. The MI50 at $180/32GB is the best capacity-per-dollar until ~2027-2028 when A100s decommission.

### 6-Card Rome Build (K11-Zeus, $2,570)

- H11DSi-NT2 dual SP3 — $400
- 2x EPYC 7252 (8c/16t each) — $90 ($45 each)
- 512GB DDR4-2933 (16x32GB RDIMM) — $400
- 6x AMD MI50 32GB — $1,080
- 4028GR-TRT GPU chassis + 2000W PSUs — $600

192GB HBM2 at 6 TB/s aggregate. Runs 70B Q4 on 2-3 cards, remaining cards run Penny/Morpheus/Shakespeare simultaneously.

### Critical Insight: Rome I/O Die

All Rome EPYC 7xx2 chips share the same I/O die. A $45 7252 has the identical memory controller, PCIe 4.0 lanes, and bandwidth as a $600 7742. For inference-only, the CPU is just a PCIe controller — the GPU does the work. The $310 saved on CPUs buys another MI50.

### LLM Throughput Estimates (bandwidth-bound)

| Model | M40 tok/s | MI50 tok/s |
|-------|-----------|------------|
| Penny (Qwen 7B Q6) | 15-20 | 55-70 |
| Morpheus (Qwen 14B Q6) | 8-12 | 30-45 |
| Gemma4 12B Q8 | 6-10 | 22-35 |
| 70B Q4 (2x MI50 TP) | N/A | 15-20 |

Full build analysis at: `ecosystem_central.public.gpu_comparison` and `ecosystem_central.public.owned_hardware` (K11-Zeus entry).

## Inference Tier: GMKtec M6 Ultra — $384 All-In

**The cost-effective inference node.** Runs GLM 4.7 Flash Q8 and GPT-OSS 20B Q8.

| Component | Cost |
|-----------|------|
| Barebones (Ryzen 5 7640HS, 760M 8CU iGPU) | $259 |
| 32GB DDR5-5600 SODIMM (2x16GB) | $85 |
| 512GB NVMe SSD | $40 |
| **Total** | **$384** |

- 6C/12T Zen 4, up to 5.0GHz
- Radeon 760M RDNA 3, 8 CUs
- RAM socketed, upgradeable to 128GB
- Dual 2.5G LAN, USB4, WiFi 6E
- Power: ~45-54W under load
- Estimated: 8-12 t/s on GLM 4.7 Flash Q8

### Why 760M over 780M for LLM Inference

LLM token generation is **memory-bandwidth-bound, not compute-bound**. Both 760M and 780M share the same DDR5 memory controller. The 780M's extra 4 CUs sit idle waiting for RAM. Paying 40% more for 5-10% faster tokens is not cost-effective for pure inference.

```
760M: 8 CUs, RDNA 3 → $259 barebones  ← BEST VALUE for inference
780M: 12 CUs, RDNA 3 → $350-400        ← marginal inference gain
```

## Training Tier: GMKtec EVO-X2 — $3,499.99

**The training machine.** Unified memory with 3x the bandwidth of socketed DDR5.

| Spec | Value |
|------|-------|
| CPU | Ryzen AI Max+ 395 (16C/32T Zen 5, 5.1GHz) |
| iGPU | Radeon 8060S (40 CUs RDNA 3.5) |
| RAM | 128GB LPDDR5X-8000 unified (soldered) |
| Bandwidth | ~256 GB/s (3x socketed DDR5) |
| LLM perf | 30-65 t/s on 70B models |
| Price | $3,499.99 (128GB/2TB) |

Runs Llama 3 70B locally. Trains GLM 4.7 Flash and GPT-OSS 20B with full QLoRA headroom. 2.2x faster than RTX 4090 for LLM inference in LM Studio (their benchmark — small batch, memory-bound workloads).

### K11-Class vs EVO-X2

| | K11-Class | EVO-X2 |
|---|----------|--------|
| Memory bandwidth | ~89 GB/s | ~256 GB/s |
| iGPU cores | 12 CU (780M) | 40 CU (8060S) |
| RAM | DDR5-5600 socketed | LPDDR5X-8000 unified |
| Max RAM | 96GB | 128GB (soldered) |
| 70B model | No | Yes, 30-65 t/s |
| Price | $1,233 | $3,499.99 |

EVO-X2 wins for training. K11 wins for flexibility (socketed RAM).

## Bootstrap Path — CPU/RAM First (Aug 2026)

The 6-MI50 Rome build is a stepping stone, not the starting line. K11-Alpha already runs 9 of 10 models on hardware we own. Phase 1: CPU/RAM nodes ($200-400) to offload light models. Phase 2: single GPU ($180-350). Phase 3: GPU fleet only after revenue proves the models.

See: `references/real-procurement-path.md` (hunt rules, price targets) and `references/ollama-multi-model-config.md` (Ollama overrides, pull commands).

## MI50 Instinct — The M40 Killer (Added Jul 31, 2026)

AMD Radeon Instinct MI50 32GB HBM2. Chinese secondhand market, ~$180/card.

### MI50 vs M40

| | M40 (our fleet) | MI50 |
|---|---|---|
| VRAM | 24GB GDDR5 | 32GB HBM2 |
| Bandwidth | 288 GB/s | 1,024 GB/s (3.6x) |
| Arch | Maxwell 2015, 28nm | Vega 20 2018, 7nm |
| FP16 | ❌ None | ✅ 26.8 TFLOPS |
| TDP | 250W | 300W |
| Cooling | Passive | Passive |
| Used price | ~$100-150 | ~$150-200 (Chinese) |

**Estimated LLM throughput (bandwidth-bound):**

| Model | M40 | MI50 |
|---|---|---|
| Penny (7B Q6) | 15-20 t/s | 55-70 t/s |
| Morpheus (14B Q6) | 8-12 t/s | 30-45 t/s |
| Gemma4 12B Q8 | 6-10 t/s | 22-35 t/s |

**Why it wasn't on our radar:** Limited production (AMD had ~2% DC GPU share in 2018). ROCm only became usable for LLMs in 2024. Supply flows through Chinese HPC decommissions in waves — when available, buy in bulk.

### MI50 Inference Node — Rome Platform (minimum 7xx2, NEVER Naples 7xx1)

Brian's mandate: AVOID EPYC 7xx1 entirely. Rome 7xx2 minimum. For pure inference, the cheapest dual-socket Rome CPU is sufficient — CPU is just a PCIe controller and model loader.

**2-Card Build (~$1,050):** H11SSL-i + EPYC 7252 ($45 CPU), 64GB DDR4-3200, 4U fan-wall chassis. 64GB HBM2, two independent engines.

**6-Card Build (~$2,350):** H11DSi-NT2 + 2x EPYC 7252 ($90 total), 128GB DDR4, 4028GR-TRT GPU chassis. 192GB HBM2 at 6 TB/s. Runs 70B Q4 on 2-3 cards + spare GPUs for smaller models. Sized for production 70B+ workloads.

**CPU selection rule for inference:** Cheapest dual-socket Rome (7252, $45) is sufficient. Never P-series (single socket only). Save CPU money for more GPUs.

**Thermal note:** 3+ passive cards need GPU chassis (4028GR-TRT). 2 cards fine in 4U with fan wall.

```
TRAINING (96-128GB):   K11-Bravo, EPYC 7001P, EVO-X2
                        → QLoRA fine-tuning, full model training
                        → Needs headroom for optimizer states, gradients, activations

INFERENCE (32GB):       GMKtec M6 Ultra
                        → Run trained models at Q8
                        → One model per node, swap with ollama pull
                        → Cheap, low power, run 24/7
```

## Vision Model Evaluation on a 12GB A2000

Use this lane when selecting or benchmarking multimodal models for a dedicated 12GB NVIDIA A2000 (including the 12GB variant). Treat model fit and model quality as separate decisions.

1. Recover the exact candidate repos and identify the exact multimodal checkpoint and projector files. Prefer Hugging Face `?local-app=llama.cpp` plus the repository tree API; do not infer availability from a model name.
2. Read `config.json` and calculate weight memory plus KV cache at the target context. For multimodal models, include the vision encoder and projector overhead. A generic `parameters x quant` table is only a screening estimate.
3. Benchmark the actual A2000 with `nvidia-smi` at the intended context length, image resolution, batch size, and image count. Record peak VRAM, tokens/sec, OCR accuracy, extraction latency, and failure rate.
4. Use a representative DealsDesk test set: listing photos containing RAM labels, GPU brackets, PSU wattage, drive trays, and condition text. Compare against manual transcriptions or a verified reference, not generic benchmark claims.
5. Rank models by task fit, not benchmark popularity. For hardware grading, OCR/extraction reliability, structured JSON output, and throughput usually matter more than broad general-vision scores.
6. Do not claim two vision models can run simultaneously until the measured combined peak is known. Test one primary at a time, then profile the intended multi-model topology.
7. Keep every benchmark figure provisional until it is reproduced on the actual A2000. The supplied candidate matrix is a planning hypothesis, not verified performance; replace estimates with measured peak VRAM, OCR accuracy, latency, throughput, and failure rate before making a production recommendation.
8. Write the measured result and exact commands into the second brain; archive or mark unsupported estimates expired rather than preserving them as facts.

See `references/vision-model-evaluation-12gb.md` for the candidate matrix, measurement template, and pitfalls.

## ⚠️ PITFALL: Never Guess Hardware Prices

**Always consult `altair.hardware_prices` table before quoting any hardware cost.** Web search snippets show wildly inaccurate prices (scalper listings, outdated pages, different regions). Brian has paid real money for real hardware — those verified prices are the only reliable numbers.

```sql
-- Verified prices only
SELECT make, model, spec, price, purchase_date 
FROM altair.hardware_prices 
WHERE verified = true 
ORDER BY category, price;
```

If a price isn't in the table and verified, say so. Don't fabricate. Don't extrapolate from web snippets. "I don't have a verified price for that" is the correct answer.

### Verified Pricing Reference (Brian's actual purchases)

| Component | Price | Date |
|-----------|-------|------|
| GMKtec K11 barebones | $469 | Jun 2026 |
| 96GB DDR5-5600 SODIMM (2x48GB) | $699 | Jun 2026 |
| 1TB NVMe SSD | $65 | Jun 2026 |

**Do not quote DDR5 SODIMM prices below these reference points.** 64GB is NOT $150 — it's proportionally ~$466 based on the verified 96GB at $699.

## Strix Point Alternative: ACEMAGIC F5A — $639 Barebones

Socketed DDR5, OCuLink, Ryzen AI 9 HX 370. With discount code ACEFANF5A.

| Component | Cost |
|-----------|------|
| Barebones (Ryzen AI 9 HX 370, 890M 16CU) | $639 |
| 64GB DDR5-5600 SODIMM (2x32GB) | ~$466 |
| 1TB NVMe | ~$65 |
| **Total** | **~$1,170** |

- 12C/24T Zen 5, RDNA 3.5 890M (16 CUs)
- Socketed DDR5-5600, up to 128GB
- OCuLink, Dual USB4, Dual 2.5G LAN, Wi-Fi 7
- Better CPU/iGPU than K11, slightly cheaper at 64GB, but less max RAM

### Key Tradeoff: F5A vs K11

| | F5A (Strix Point) | K11 (Hawk Point) |
|---|---|---|
| Architecture | Zen 5 + RDNA 3.5 | Zen 4 + RDNA 3 |
| iGPU | 890M (16 CU) | 780M (12 CU) |
| Max RAM | 128GB socketed | 96GB socketed |
| Barebones price | $639 | $469 |
| With 64GB | ~$1,105 | ~$935 |
| With 96GB | ~$1,338 | $1,168 |

F5A wins on CPU/iGPU quality. K11 wins on price at any RAM configuration. For LLM inference, memory bandwidth is the bottleneck — the iGPU difference matters less than total RAM capacity.

## Funding Path (DealsDesk-Powered)

Every server Brian flips funds hardware. Target profile:
- Buy: $30-75 (Dell PowerEdge, HP Z-series, Supermicro)
- Sell: $200-500 (part out or whole on eBay)
- Profit: $100-400 per flip

| Target | Cost | Flips |
|--------|------|-------|
| GMKtec M6 Ultra (inference) | $384 | 3-4 |
| EVO-X2 (training) | $3,499.99 | 29-35 |

## Budget Tier: Qwen 2.5 7B Fleet on Repurposed Hardware

**Any machine with 8GB+ RAM can run Qwen 2.5 7B at Q4-Q8.** DDR3, DDR4 — doesn't matter. The model loads once, stays in RAM, responds in <500ms. Sub-second classification on scrap hardware.

### Proxmox DDR3 Fleet Pattern

One old DDR3 server with 128GB RAM → Proxmox → 10 VMs → 10 Qwen workers. 20 classifications/sec. Zero new hardware cost.

Use cases: deal triage, seller response classification, listing quality filter, price reasonability check, scam detection.

See `ecosystem-orchestration` → `references/model-fleet-architecture.md` for full model hierarchy and integration details.

### CPU Inference Overflow (Mini PC Tier)

For batch processing when GPU capacity is saturated, DDR5 mini PCs provide cost-effective CPU inference.

**Requirements:** 64GB DDR5, GPU 660M/680M/760M/780M, OCuLink, at least one 2.5GbE, $200-320 barebone.

| Model | CPU | GPU | OCuLink | 2.5GbE | DDR5 | Price | Notes |
|-------|-----|-----|---------|--------|------|-------|-------|
| GMKtec K12 | Ryzen 7 H255 | 780M | ✅ | ✅ (dual) | ✅ (64GB) | ~$250 | Budget option |
| FIREBAT MN56 | Ryzen 8745HS | 780M | ✅ | ✅ (dual) | ✅ (64GB) | ~$275 | Newer Zen 4 CPU |

**Use case:** Run Qwen 3.6-35B-A3B Q4/Q6 on CPU for batch discovery tasks. Slower than GPU but adequate for overflow and background processing. The 35B-A3B MoE model only activates 3B of 35B params per token, making CPU inference workable.