# Architecture Deliberation: Task 7 — Next Training Model/Quantization/LoRA Selection (Jul 18, 2026)

## Context
Deliberation by MEGHAN ASSIST 1 (Revenue Operations Analyst) on architecture choice for next training run after `train_altair_brain` retirement (Jul 12, 2026).

**Current state:**
- Completed: Unsloth 4-bit QLoRA on Gemma 4 12B (LoRA r=16, alpha=32)
- Training: 55.5hrs CPU-only on K11-Alpha (709 steps, loss 0.0763)
- GPU capacity: 4× RTX 3060 12GB (inference-only, no training VRAM)
- Next GPU node: EVO-X2 ($1,499, 128GB DDR5) or EPYC 9004 DDR5 platform (Task 2)

## Options Evaluated

### Base Model Candidates
| Model | Sizes | Notes |
|-------|-------|-------|
| **Qwen 3** | 14B / 32B | Strong reasoning, good Unsloth support (Qwen 3.6-35B-A3B in Studio) |
| **Gemma 5** | 12B / 27B | Google DeepMind, full fine-tuning recipes, Pareto frontier on benchmarks |
| **Llama 4** | 8B / 70B | Meta, Apache 2.0, 8B fits 12GB VRAM in 4-bit |

### Quantization Tradeoffs
| Quantization | VRAM (14B) | Quality vs fp16 | Training Speed | Hardware Fit |
|--------------|------------|-----------------|----------------|--------------|
| **4-bit QLoRA (NF4)** | ~8-10 GB | ~95-98% | Fastest | ✅ RTX 3060 12GB, EVO-X2 |
| **8-bit QLoRA** | ~14-16 GB | ~98-99% | Moderate | ⚠️ Needs >16GB VRAM |
| **fp16 LoRA** | ~28-32 GB | 100% (baseline) | Slowest | ❌ Needs A100/H100 |
| **Full fine-tune fp16** | ~112 GB (14B) | 100% | Slowest | ❌ Multi-GPU only |

**Key finding (Unsloth docs):** "QLoRA uses 4-bit, LoRA uses 16-bit. LoRA consumes 4× more VRAM than QLoRA. QLoRA is default choice for consumer GPUs."

### LoRA Rank Tradeoffs
| Rank | Params (14B) | VRAM Overhead | Quality Gain | Use Case |
|------|--------------|---------------|--------------|----------|
| **r=16** (current) | ~40M | Baseline | Baseline | Instruction following, style transfer |
| **r=32** | ~80M | +~1-2 GB | Marginal | Domain knowledge injection |
| **r=64** | ~160M | +~3-4 GB | Diminishing returns | Complex reasoning adaptation |
| **Full fine-tune** | 14B | 4× LoRA | Maximum | Only with >80GB VRAM |

**Unsloth guidance:** "Start with r=16 for LoRA rank — increase to 32 or 64 only if validation loss plateaus."

## Evidence Summary

**VRAM Requirements (Unsloth requirements doc):**
- QLoRA 4-bit 14B: ~10 GB minimum
- QLoRA 4-bit 32B: ~20 GB minimum
- LoRA 16-bit 14B: ~35 GB minimum (4× QLoRA)

**Quality Tradeoffs (PromptQuorum 2026):**
- QLoRA 4-bit vs LoRA 16-bit: "2% quality difference negligible for most domain-adaptation tasks"
- LoRA r=16 vs r=32: Diminishing returns after r=32 for most tasks
- Full fine-tune only justified for medical/legal precision tasks with >80GB VRAM

**Model Comparisons (Convly AI Jun 2026):**
- Qwen 3 14B vs Gemma 3 12B: Qwen stronger on reasoning, Gemma better on-device
- Gemma 4 27B beats Gemma 3 27B by 25+ pts on AIME 2026
- Qwen 3.5-9B trains on free T4; 27B needs Pro L4/A100

## Recommendation

**Primary: Qwen 3 14B + 4-bit QLoRA + LoRA r=16 (Unsloth)**

Rationale:
1. **Hardware fit:** 14B 4-bit QLoRA fits RTX 3060 12GB (inference) and EVO-X2 128GB DDR5 (training with system RAM offload)
2. **Proven pipeline:** Unsloth has Qwen 3.6 support, Qwen 3.6 MoE training optimized
3. **Quality/performance:** 4-bit QLoRA at r=16 achieves ~95% of full fine-tune quality at 1/4 VRAM
4. **Risk mitigation:** Current Gemma 4 12B pipeline proven at 709 steps/55.5hrs CPU — Qwen 3 14B similar scale

**Secondary (if GPU node arrives): Gemma 5 12B + 4-bit QLoRA + r=16**
- Google provides full fine-tuning recipes and notebooks
- Strong benchmarks on coding/reasoning
- Same VRAM profile as current proven run

**Defer: 8-bit, fp16, r=32+, full fine-tune, 32B/70B models**
- Require hardware not yet procured (Task 2)
- Diminishing returns for agent-specialization use case
- CPU training infeasible beyond 14B 4-bit

## Decision Gates

| Gate | Condition | Action |
|------|-----------|--------|
| **GPU node procured** | EVO-X2 or EPYC 9004 online | Re-evaluate 32B models, 8-bit, r=32 |
| **Validation loss plateaus** | r=16 loss stagnates >500 steps | Increase to r=32 on next run |
| **Domain precision required** | Legal/medical agent needed | Budget for fp16 LoRA on A100 cloud |

## Artifacts
- Web research: Unsloth VRAM requirements, QLoRA vs LoRA tradeoffs, LoRA rank guidance, model benchmarks
- Live ecosystem data: train_altair_brain retirement post-mortem (Jul 12), K11-Alpha CPU performance baselines
- Hardware constraints: 4× RTX 3060 12GB inference-only, EVO-X2 $1,499 pending (Task 2)

---
*Deliberation completed Jul 18, 2026. Next review: GPU node procurement (Task 2) or validation loss plateau.*