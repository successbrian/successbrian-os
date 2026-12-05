> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Colibrì — frontier MoE inference on affordable hardware

Verified Sep 16 2026 against the live repo (github.com/JustVugg/colibri), v1.11.0. Author Vincenzo Fornaro (JustVugg), Apache 2.0. "Colibrì" = Italian for hummingbird — named for streaming tiny expert blocks instead of loading the whole model.

## Core idea
- Pure-C, zero-dependency MoE inference engine. Streams routed-expert weights from NVMe SSD on demand instead of holding the whole model in RAM — treats VRAM/RAM/NVMe as ONE memory hierarchy.
- No GPU required. Runs frontier MoE models 744B → 2.8T on consumer hardware.
- Quantization is baked into the containers (int4 group-scaled on routed experts, dense stays bf16/fp8); Colibrì itself never silently changes precision.

## Model roster (v1.11.0) — disk / RAM / build
| Model | Params/active | Disk | RAM | Build |
|---|---|---|---|---|
| OLMoE (AI2) | 7B/1B | ~7GB (int8) | 8GB | `make -C c olmoe` |
| Qwen3.6 (Alibaba) | 35B/3B | ~20GB (int4-gs64) | 24GB full-residency | `make -C c qwen36` |
| GLM-5.2/5.3 (Z.ai) | 744B/40B | ~372GB | 16GB min, 24GB comfortable | `make -C c glm` |
| GLM-5.3-Flash (Z.ai) | 321B/40B | ~195GB | 25GB | `make -C c glm53` |
| Inkling (Thinking Machines) | 975B/41B | ~469GB | 25GB (int4 dense) | `make -C c inkling` |
| Kimi K3 (Moonshot) | 2.8T/104B | ~1.6TB (native MXFP4) | 32GB+ | `make -C c kimi_k3` |
| DeepSeek V4 Flash | 284B/13B | ~167GB (REAP 150B ~85GB) | 16-32GB | `make -C c deepseek-v4` |
| DeepSeek V4.1 Flash | 552B/16B | ~510GB | — | `make -C c deepseek_v41` |
| Qwen3.8-Flash-Next (Alibaba) | 125B/6B | ~185.5GB (FP8) | 16-24GB | `make -C c qwen38` (CPU only) |

Preferred containers:
- GLM-5.3 (newer checkpoint, prefer over 5.2): `Justvugg/GLM-5.3-colibri-int4-g64` (Sep 6 2026).
- GLM-5.2 (reference): `mastouri/GLM-5.2-colibri-int4-g64-with-int8-mtp`. Use gs64, NOT per-row int4 (per-row ~9pp worse + caused think-loops). MTP head must be int8 not int4 (int4 → 0% draft acceptance).

## Install / run
- Prebuilt release tar (no compiler needed), OR `git clone` + `cd c` + `./setup.sh` (gcc+OpenMP). Launcher = Python (`coli`); engine = pure C.
- `./coli convert --model /nvme/glm52_i4` — one-time resumable download+convert (never needs full 756GB at once).
- Run: `COLI_MODEL=/nvme/glm52_i4 ./coli chat|serve|web|plan|doctor|tune`.

## Vulkan backend (AMD iGPU — the key for Brian's Radeon boxes)
- `make glm VK=1` (needs libvulkan + glslc). Env: `COLI_VULKAN=1 COLI_VK_DENSE=1 COLI_VK_ATTN=1`.
- Runs decode compute on ANY Vulkan 1.2 GPU via Mesa/RADV — including AMD cards ROCm dropped. Discrete cards need ReBAR; unified-memory APUs (680M/780M iGPU) unaffected.
- Measured 1.7-1.8 tok/s GLM-5.2 on an RX 9070 (RDNA4). A 12-CU iGPU (680M) gives a small bump at best. Disk I/O is the real bottleneck — "speed is set by your disk."

## NVMe wear (common worry)
- Read-only streaming: NAND endurance = TBW (writes), and Colibrì only writes the one-time ~372GB install + tiny telemetry. Reads don't wear drives.
- But drive READ throughput = your tok/s. Use fast PCIe 4.0 TLC (DRAM helps); QLC/DRAM-less crawls.

## Lumabri (P2P swarm successor — VERIFIED real)
- `JustVugg/lumabri`: "Run huge MoE models from a swarm of peers, with the colibri engine. Pure C."
- Machines join without downloading the model; pull activation blocks from peers on demand. Matches Brian's original "network two AOOSTARs" plan exactly.

## Brian hardware mapping (Sep 16 2026)
- AOOSTAR 6850H / Radeon 680M (RDNA2) / 24GB LPDDR5 soldered / 3× M.2 NVMe = "comfortable" for GLM-5.2/5.3 744B (16GB min). Runs it, at ~0.3-2 tok/s CPU-bound.
- K11 Alpha/Bravo (Ryzen 9 8945HS, 90GB DDR5, Radeon 780M) = bigger headroom.
- Kimi K3 2.8T needs 32GB+ / 1.6TB → K11 territory, not AOOSTAR.

## Pitfalls
- Gemini claimed GLM-5.2 needs "~25GB minimum RAM" — WRONG. README says 16GB min / 24GB comfortable. Verify model specs against the repo, never Gemini.
- "calibri" (the font) ≠ "Colibrì" (the engine) — spelling matters for search; zero-hits on the misspelling is expected.
