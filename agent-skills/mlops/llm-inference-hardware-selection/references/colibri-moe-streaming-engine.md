> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Colibrì — SSD-Streaming MoE Inference Engine

Verified against the live repo Sep 2026: https://github.com/JustVugg/colibri
(v1.11.0, Apache 2.0, author Vincenzo Fornaro / "JustVugg").
Swarm successor: https://github.com/JustVugg/lumabri

## What it is
Pure-C, zero-dependency MoE inference engine. Streams routed-expert weights from
NVMe SSD on demand instead of loading the whole model into RAM/VRAM — treats
VRAM/RAM/NVMe as a single tiered hierarchy ("AI memory multitiering"). One C file
per model, one `coli` front end (`coli chat` / `coli serve` / `coli web`).

## Why it changes hardware math
The classic Q4/Q8 tables assume the full model fits in fast memory. Colibrì
streams experts off NVMe, so the RAM floor drops to a working set (dense layers +
hot-expert cache) rather than the full model. A 744B MoE runs on 16GB min / 24GB
comfortable — no GPU. Cost: speed (disk I/O is the bottleneck).

## Precision — it's group-scaled int4, not full precision
Containers ship int4 (group-scaled g64/gs64) routed experts with the dense layers
kept higher precision (bf16 or fp8). Some models are 4-bit NATIVE from the vendor
(QAT): Kimi K3 (MXFP4), DeepSeek V4 Flash/V4.1 (fp4). 744B × 4 bits ≈ 372GB
(vs ~1.5TB bf16). Use gs64, NOT per-row int4 (per-row measures ~9pp worse and
caused the think-mode-loop bug #455). README default: never silently change precision.

## Confirmed model roster (disk / RAM / build)
| Family | Params | Disk | RAM | Build |
|---|---|---|---|---|
| GLM-5.2/5.3 | 744B / 40B | ~372GB | 16GB min, 24GB comfy | `make -C c glm` |
| GLM-5.3-Flash | 321B / 40B | ~195GB | 25GB | `make -C c glm53` |
| Inkling | 975B / 41B | ~469GB | 25GB (int4 dense) | `make -C c inkling` |
| Kimi K3 | 2.8T / 104B | ~1.6TB | 32GB+ | `make -C c kimi_k3` |
| DeepSeek V4 Flash | 284B / 13B | ~167GB (REAP 150B ~85GB) | 16-32GB | `make -C c deepseek-v4` |
| DeepSeek V4.1 Flash | 552B / 16B | ~510GB | — | `make -C c deepseek_v41` |
| Qwen3.8-Flash-Next | 125B+51B n-gram / 6B | ~185.5GB | 16-24GB | `make -C c qwen38` (CPU only) |
| Qwen3.6 | 35B / 3B | ~20GB | 24GB full-resident | `make -C c qwen36` |
| OLMoE | 7B / 1B | ~7GB | 8GB | `make -C c olmoe` |

NONE needs a GPU. A GPU only ever makes it faster.

## GPU backends — CUDA + Metal + VULKAN (AMD via RADV)
- CUDA (NVIDIA) and Metal (Apple) are the fast paths.
- VULKAN (opt-in): `make glm VK=1` (needs libvulkan + glslc). Targets ANY Vulkan 1.2
  GPU via Mesa/RADV — INCLUDING AMD iGPUs (Radeon 680M/780M) and cards ROCm dropped
  (e.g. Polaris RX 580). Env: `COLI_VULKAN=1 COLI_VK_DENSE=1 COLI_VK_ATTN=1`.
  - Discrete cards need ReBAR (else host-visible slice ~256MB → slower than CPU).
  - Unified-memory APUs (iGPU) are unaffected.
  - Measured 1.7-1.8 tok/s GLM-5.2 on RX 9070 (RDNA4). An iGPU's 12-16 CUs = far less.
  - Degrades to CPU path on failure — never corrupts output.

## Requirements & speed
- RAM: 16GB min / 24GB "comfortable" for GLM-5.2/5.3 744B (README table). Repo
  example shows "resident 9.9 GB" int4 CPU streaming. (Gemini's "25GB minimum"
  was WRONG — always trust the README table over Gemini's numbers.)
- Storage: ~372GB for 744B int4-gs64 (REAP-pruned DeepSeek V4 Flash 150B = 85GB).
- Speed: CPU streaming ~0.3-2 tok/s; GPU-resident ~4 tok/s; Vulkan RX 9070 ~1.7.
  A 500-token answer on CPU = ~4-25 min. Demo speed, not production deep-research.
  For real throughput, DeepSeek API + agent fleet beat local 2 tok/s by a mile.

## NVMe wear — reads, not writes
Colibrì is a READ-ONLY streamer (pulls experts every token). It writes essentially
nothing — the one-time ~372GB model install + tiny telemetry. NAND endurance is
rated in writes (TBW), so constant reading does NOT wear the drive. It DOES
saturate read bandwidth (~3-22 GB/s during decode) — that IS your tok/s, so use a
fast PCIe 4.0 TLC (ideally DRAM) drive; QLC/DRAM-less crawls. No swap at 24GB
(resident ~10GB), so no write-thrash either.

## Install / run
- Prebuilt release tar (no compiler): unpack, `python3 coli info`.
- Or build: `git clone && cd c && ./setup.sh` (gcc + OpenMP).
- Model: `./coli convert --model /nvme/glm52_i4` (one-time, resumable) OR pull a
  pre-converted container from HF (GLM-5.2: mastouri/GLM-5.2-colibri-int4-g64-with-int8-mtp;
  GLM-5.3: Justvugg/GLM-5.3-colibri-int4-g64).
- Run: `COLI_MODEL=/nvme/glm52_i4 ./coli chat` (also `serve`/`web`/`plan`/`doctor`/`tune`).

## GLM-5.2 vs GLM-5.3
Same 744B/40B MoE family, one engine (`make -C c glm`). GLM-5.3 is the newer
checkpoint (Z.ai's current flagship); official container Justvugg/GLM-5.3-colibri-int4-g64
exists. Prefer 5.3. Caveat: the recommended 5.2 container ships an int8 MTP head
(speculative-decode speedup); the 5.3 container name lacks it, so 5.3 may decode a
touch slower until re-converted — quality same or better, footprint identical.

## Hardware-fit verdict on our nodes (Sep 2026, corrected)
| Node | RAM | NVMe | GPU | Verdict |
|------|-----|------|-----|---------|
| AOOSTAR 6850H (x2) | 24GB soldered | 3× M.2 (1TB in slot 1) | Radeon 680M (Vulkan/RADV) | YES — 24GB "comfortable" for 744B; add big NVMe; CPU-bound 0.3-2 tok/s |
| K11 Alpha | 90GB DDR5 | 1.8TB (419GB free) | Radeon 780M | YES (best) — plenty of RAM + disk |
| K11 Bravo | 90GB DDR5 | 500GB total | Radeon 780M | YES — RAM fine, disk tight for 744B (use REAP 150B or smaller) |

Bottom line: the AOOSTARs (24GB, 3× M.2) ARE viable Colibrì hosts for GLM-5.2 744B
— 24GB is "comfortable", not marginal. Both AOOSTARs are logged as ai_inference
nodes (inv_builds 30/31, is_active_utility=true). Vulkan/RADV gives the iGPU a
modest compute path. Demo speed (0.3-2 tok/s), not production.

## Lumabri — VERIFIED (was previously flagged unverified)
Lumabri (JustVugg/lumabri) is REAL: "Run huge MoE models from a swarm of peers,
with the colibri engine. Pure C." P2P swarm shares storage/compute/replication; a
node joins without downloading the model, pulling activation blocks from peers.
Confirmed via GitHub repo search Sep 16 2026. Also seen: dyKiU/qvac-lumabri
(adapter), Ayni-ai/mesh (swarm + marketplace, "Colibri + Lumabri upstream").
Natural fit for Brian's TWO AOOSTARs = a two-node mini-swarm.
