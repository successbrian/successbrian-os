---
name: hardware-scoring
description: Score systems for AI + workload value, ranked vs budget.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Scoring Engine

Two independent 0-100 scores + role fitness + value-for-price, computed
deterministically from specs (never vibes). Answers: "given a $X budget, what's
the best AI box / scraper / DB server / web server?"

Script: `/home/successbrian/scripts/hardware_scorer.py`
Table:  `public.hardware_scores` (ecosystem_central)

## The model

- **AI score** (0-100) — inference/training:
  memory bandwidth 40% (inference is BANDWIDTH-BOUND, not compute-bound),
  VRAM/unified-memory 20%, GPU FP16 compute 15%, RAM 15%, PCIe 10%.
- **Workload score** (0-100) — general compute:
  threads 35%, per-core perf 20%, RAM 15%, storage 15%, network 15%.
- **Role fitness** — re-weighted: inference, scraper, web_server, db_server, network.
- **Value** — score / price (AI points per $, workload points per $).

Normalization ceilings (raw -> 100): bandwidth 256 GB/s | VRAM 128 GB |
FP16 30 TFLOPS | RAM 128 GB | 64 threads.

## Key facts baked in

- Memory bandwidth = MT/s × 8 bytes × channels (DDR5-5600 dual = 89.6 GB/s,
  LPDDR5X-8000 quad = 256 GB/s, DDR4-3200 quad = 102.4 GB/s).
- iGPU VRAM = min(system RAM, UMA cap); iGPU bandwidth = system RAM bandwidth.
- Discrete GPU bandwidth = its own VRAM bandwidth (MI50 HBM2 = 1024 GB/s).
- GPU tier (verified): 780M 12CU RDNA3 > 680M 12CU RDNA2 > 760M 8CU RDNA3 > 660M 6CU RDNA2.

## Usage

    python3 hardware_scorer.py                          # rank all by best-role score
    python3 hardware_scorer.py --role inference --budget 600
    python3 hardware_scorer.py --role inference --by-value   # AI points per $
    python3 hardware_scorer.py --persist                # write scores to DB

Add a system to `KNOWN_SYSTEMS` (dict) or extend `CPU_REF` / `GPU_REF` for new
hardware. Then `--persist` to refresh the DB.

## Reference result (Aug 2026)

Best AI value per $: RTX 3060 node (0.113) > DL380 Gen8 (0.089) > M6 Ultra (0.084)
> ... > EVO-X2 (0.026). The EVO-X2 is the AI king (91.8) but 40x worse value than
the cheap boxes. That spread is the whole point: match the budget, not the best box.

## Pitfalls

- The weights and ceilings are TUNABLE judgment calls — Brian is the authority
  on what matters for his workload. Don't change them without checking with him.
- Only ~11 systems in the reference + 4 rows in public.platforms. The model is
  only as good as the spec data fed to it. Expand CPU_REF/GPU_REF before trusting
  it on unfamiliar hardware.
