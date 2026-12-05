---
name: model-fleet-locked
description: Locked model fleet decisions — no changes without Brian approval
version: 1.0.0
tags: [models, fleet, decisions, locked]
---

# Locked Model Fleet (Jul 31, 2026)

> **CORRECTION (Aug 27, 2026):** The "locked" framing in this skill was
> agent-generated, NOT Brian's binding decision. Brian has stated clearly:
> nothing is written in stone and is always modifiable; he personally never
> locked the MI50 or any specific GPU/hardware choice (he doesn't know what an
> MI50 is). Model NAMES (Penny/Morpheus/Shakespeare/Prometheus) are Brian's.
> Hardware/quant/GPU specs below are RECOMMENDATIONS to re-validate, not law.

Brian approved and locked. No additions without explicit approval.

## Decision Authority

Model fleet, inference, and training decisions are **Brian's alone**. Agents may
recommend, but never decide. This includes: which models to train, freeze/prioritize
the training queue, model selection, and deployment (merge → GGUF → Ollama → agent).

**Voided (Aug 19, 2026):** the Jul 18 Saturday Deliberation recorded a "FREEZE
training queue" verdict from Lyra as consensus. That was an agent overstep — it is
void and was never Brian-approved. The `altair-brain-v1` deployment (trained adapter
exists at `~/.hermes/profiles/altair/models/altair-brain-v1/`, loss 0.0763) is
therefore back on the table pending Brian's call.

## Source of Truth — AnythingLLM (Brian's Documented Wishes)

Brian records his design decisions in **AnythingLLM** (69K+ documents). Before any
agent proposes or makes a model / inference / training / architecture decision, it
MUST query AnythingLLM for Brian's documented wishes and MUST NOT contradict them
without Brian's explicit approval.

Key documents to query first:
- `altair-model-ecosystem-training.md` — full QLoRA adapter training design + priority order
- `ai-inference-BRIEF.md` — AI inference specialist brief (CPU/GPU inference hunting)
- `raw-ai-inference-fleet-hardware-infrastructure` — fleet CPU/GPU inference hardware plan
- `Optimized_Model_Relay_and_Efficiency_Protocol.md` — model relay / efficiency
- `SBOS_AGENT_ARCHITECTURE.md` — agent architecture

The Jul 18 freeze was a double violation: `altair-model-ecosystem-training.md`
(updated Jul 29, *after* the freeze) documents an ACTIVE training design with a
"Training Priority Order" — the opposite of "freeze the queue." Agents issued the
freeze WITHOUT querying AnythingLLM. Never let this happen again.

## Fleet (current truth — verified on k11-alpha 2026-09-29)

| Model | Base | Quant | Hardware | Purpose |
|-------|------|-------|----------|---------|
| Chuck | MiniCPM5 2B | Q8_0 | 780M iGPU (shared), :11439, ctx 8K — service installed but disabled | Lead tagging, routing |
| Penny | Qwen 2.5 7B | Q6_K | 780M iGPU (shared), :11438, ctx 16K, llama-server | Fast extraction |
| Morpheus | Qwen 2.5 14B | Q6_K | 780M iGPU (shared), :11437, ctx 32K, llama-server | Deep analysis |
| Shakespeare | llama3.3 70B | Q4 | X79 node, 2x Tesla M40 24GB (permanent home per Brian 2026-09-27) | Content writing |
| Prometheus | Gemma 4 26B A4B | Q8 per Jul-31 lock (weight file on k11 is Q6) | Not deployed — no service | Intelligence pipeline |

### Superseded (2026-09-29) — previous Fleet table, kept as history

| Model | Base | Quant | Hardware | Purpose |
|-------|------|-------|----------|---------|
| Penny | Qwen 2.5 7B | Q6 | RTX 3060 12GB | Fast extraction |
| Morpheus | Qwen 2.5 14B | Q6 | 780M 16GB | Deep analysis |
| Shakespeare | llama3.3 70B | Q4_K_M | 2-3x MI50 | Content writing |
| 26B Abliterated | Gemma 4 26B A4B | Q8 | 2x MI50 | Intelligence pipeline |

## Configurations

- 26B Abliterated Q8 32K: 2x MI50, 36GB/64GB
- 26B Abliterated Q8 128K: 2x MI50, 61GB/64GB
- Shakespeare Q4_K_M: 2-3x MI50, ~42GB weights

## Related Hardware

- K11-Zeus planned: H11DSi-NT2, 2x EPYC 7252 ($45 each), 512GB, 6x MI50, ~$2,570
- EPYC 7xx1 (Naples) AVOIDED — 7xx2 Rome only
- MI50 at $180/32GB confirmed best bandwidth-per-dollar until ~2027
