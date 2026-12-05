# Gemma 4 31B FP16 — Full Deployment Specs

**Session:** 2026-07-30 Idemia shift with Brian
**Source:** Wikipedia + Google blog posts + direct hardware analysis

## Model Specs

- **Architecture:** Gemma 4 31B Dense, decoder-only transformer with GQA
- **Context:** 128K (edge) / 256K (larger models). 31B qualifies as "larger."
- **Modality:** Vision + text. No native audio (audio only on E2B/E4B).
- **License:** Apache 2.0 (open weights)
- **Ranking:** #3 on Arena text leaderboard (competes with 70B-400B models)
- **Release:** April 2, 2026

## Hardware Platform

4 × X79 dual-socket boards (SJS/SEJISHI Chinese OEM), each with:
- 2 × Intel Xeon E5-2650 v2 (8C/16T per CPU)
- 2 × NVIDIA Tesla M40 24GB (288 GB/s, Maxwell, no tensor cores)
- 64GB DDR3 ECC (quad-channel)
- 2 × PCIe x16 slots (orange), 2 × PCIe x1/x4 slots (black)
- 1 × onboard 1GbE RJ45
- 1 × PCIe x1 1GbE card (private inference network)

## Network

- Public: onboard 1GbE → management switch → internet/DB
- Private: x1 1GbE cards → $20 unmanaged 5-port switch → inter-board inference traffic
- No 10GbE required at M40 speeds — GPU cores bottleneck way before 1GbE

## Deployment Table

```
Mode      Boards  GPUs  DDR3     Context  VRAM+RAM  Speed
────────  ──────  ────  ───────  ───────  ────────  ────────
Fallback  1       2     64GB     32K      48+64     0.5-2 t/s
Fast      2       4     0        32K      96+0      1-3 t/s
Deep      2       4     128GB    128K     96+128    0.5-1.5 t/s
Max       2       4     128GB    256K     96+128    0.3-1 t/s
```

## Why Extra Boards Don't Help

- 3+ boards for 31B: overkill. No speed gain. More network hops = slower.
- 4 boards (all 8 M40s): burns entire fleet. No room for Penny/Morpheus.
- Extra VRAM beyond 96GB only helps if running multiple 31B instances or 70B+ models.
- The M40 Maxwell cores are the bottleneck at all context levels — not the GPU count.

## Context Window Math

Gemma 4 31B FP16 with GQA:
- Weights: 62GB (fixed)
- KV cache per token: ~393KB (2 × num_layers × num_kv_heads × head_dim × 2 bytes)
- Per 1K tokens: ~393MB KV cache
- 32K context: ~12.6GB KV → 74.6GB total
- 128K context: ~50.3GB KV → 112.3GB total  
- 256K context: ~100.6GB KV → 162.6GB total

At 256K, KV cache exceeds weights — context is the real capacity driver, not the model size.
