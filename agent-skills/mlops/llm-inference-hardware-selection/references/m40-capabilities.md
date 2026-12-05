# Tesla M40 — 24GB Maxwell Inference Card

**First unit received:** Jul 30, 2026 | **Fleet target:** 8 units across 4 X79 nodes

## Specifications

| Attribute | Value |
|-----------|-------|
| Architecture | Maxwell (GM200, 2015) |
| VRAM | 24GB GDDR5 |
| Memory bandwidth | 288 GB/s |
| Tensor cores | ❌ None |
| FP16 acceleration | ❌ None |
| PCIe | 3.0 x16 |
| Form factor | Dual-slot, passive |
| Power | 250W TDP |

## Our Official Models on M40

GGUF inference (llama.cpp), realistic tok/s:

| Model | Config | Weights | Tok/s |
|-------|--------|---------|-------|
| Penny (Qwen 2.5 7B) | Q6 | ~6-7GB | 15-20 |
| Morpheus (Qwen 2.5 14B) | Q6 | ~10GB | 8-12 |
| Gemma4 (Gemma 4 12B) | Q8 | ~12GB | 6-10 |
| Qwen 3.6-27B | Q6 | ~16GB | 4-7 |

## M40 vs RTX 3060 12GB

| | M40 | 3060 |
|---|-----|------|
| VRAM | 24GB | 12GB |
| Bandwidth | 288 GB/s | 360 GB/s |
| Tensor cores | ❌ | ✅ |
| Penny speed | 15-20 tok/s | 50-80 tok/s |

**M40:** capacity card. Loads what 12GB can't. **3060:** speed card. Penny's home.

## Fleet Plan (4 X79 nodes, 2 M40s each = 192GB VRAM)

Per-node: 2x E5-2650 v2, 64GB DDR3, 2x M40.
Net: built-in 1GbE (public) + x1 1GbE card (private inference mesh).

## Can / Cannot

✅ Serve Penny, Morpheus, Gemma4 at usable speed
✅ Run a Hermes agent at 8-12 tok/s (monitoring, batch tasks)
✅ QLoRA up to 14B
❌ Interactive chat at modern speeds
❌ Flash attention or tensor parallelism
❌ Compete with even a $200 3060 on speed
