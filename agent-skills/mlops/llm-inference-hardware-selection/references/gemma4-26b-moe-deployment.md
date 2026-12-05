# Gemma 4 26B A4B MoE — Full Deployment Matrix
> Updated Jul 30, 2026 — X79/M40 fleet, Brian's official models

## Model Specs
- **Architecture:** Mixture of Experts, 26B total / 4B active per token
- **Context:** 128K native
- **License:** Apache 2.0
- **Abliterated variant:** `huihui-ai/Huihui-gemma-4-26B-A4B-it-qat-q4_0-unquantized-abliterated-GGUF` (17K downloads, GGUF)
- **Official:** `google/gemma-4-26B-A4B-it` (12.6M downloads)

## Speed advantage over 31B
At 4B active per token (vs 31B), Maxwell cores on M40 don't bottleneck. Q8 at 32K context runs 8-12 tok/s — faster than 31B FP16 at any config.

## Deployment Matrix (2× M40 24GB per X79 board)

| Mode | Boards | GPUs | DDR3 | Quant | Context | Total Mem | Est. Speed |
|------|:---:|:---:|:---:|-------|--------|-----------|:---:|
| **Fast Q8** | 1 | 2 | 0 | Q8 | 32K | ~36GB GPU | 8-12 t/s |
| **Deep Q8** | 1 | 2 | 64GB | Q8 | 128K | ~26GB GPU + 40GB RAM | 1-3 t/s |
| **Fast FP16** | 1 | 2 | 0 | FP16 | 32K | ~52GB (too big for 2 M40s alone) | N/A |
| **Fast FP16+DDR3** | 1 | 2 | 64GB | FP16 | 32K | 48GB GPU + 4GB RAM | 5-8 t/s |
| **Deep FP16** | 1 | 2 | 64GB | FP16 | 128K | 48GB GPU + 44GB RAM | 2-4 t/s |
| **256K** | 1 | 2 | 64GB | Q8 | 256K | 26GB GPU + 80GB RAM | not feasible |
| **256K** | 1 | 2 | 64GB | FP16 | 256K | ~132GB | doesn't fit |

## KV Cache Estimates (GQA, FP16)
- 32K: ~10GB
- 128K: ~40GB
- 256K: ~80GB

## Fleet Impact
All single-board configs leave 3 boards (6 GPUs) free for Penny, Morpheus, Gemma4-12B.
The 26B MoE runs on half a board — 8 instances could theoretically run across the 4-board fleet.

## Abliteration
Refusal vectors surgically removed. No "I can't help with that" refusals on people analysis, enrichment, scraping. Critical for SBOS intelligence pipeline. Available as GGUF from huihui-ai.
