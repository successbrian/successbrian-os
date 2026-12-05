> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Colibri — frontier MoE inference on consumer hardware (verified Sep 16 2026)

`JustVugg/colibri` (github.com/JustVugg/colibri) — pure-C, zero-dependency engine that
streams MoE expert weights off NVMe SSD instead of loading them into RAM. Runs frontier
models (744B → 2.8T params) on cheap boxes with NO GPU. Apache 2.0, author Vincenzo Fornaro.
NOT a fleet model — an EXTERNAL inference engine. Do not add its models to the named fleet.

## Why it matters to Brian
His two Aoostar24-680M (Ryzen 7 6850H / Radeon 680M / 24GB LPDDR5) were bought to
barely run a 72B at Q4. With Colibri the SAME boxes run GLM-5.2 (744B) — "16GB min /
24GB comfortable" per the README. Physical embodiment of his coaching thesis:
frontier AI, private, no API fees, on a ~$500 box.

## Model roster (disk / RAM — README "what each one needs")
- OLMoE 7B ~7GB / 8GB RAM
- GLM-5.2/5.3 744B ~372GB / 16GB min, 24GB comfortable
- GLM-5.3-Flash 321B ~195GB / 25GB
- Inkling 975B ~469GB / 25GB (int4 dense; else ~120GB)
- Kimi K3 2.8T ~1.6TB / 32GB+
- DeepSeek V4 Flash 284B ~167GB (REAP 150B ~85GB) / 16-32GB
- DeepSeek V4.1 Flash 552B ~510GB (203GB is n-gram memory, never in RAM)
- Qwen3.8-Flash-Next 125B ~185.5GB / 16-24GB
- Qwen3.6 35B ~20GB / 24GB (full RAM residency)
None needs a GPU. Speed is disk-bound: 0.3-2 tok/s CPU streaming, ~1.7-1.8 tok/s on a
discrete RX 9070 via Vulkan.

## Install / run
- Prebuilt release tar (no compiler) OR `git clone` + `cd c` + `./setup.sh` (gcc+OpenMP).
- Model: HF `mastouri/GLM-5.2-colibri-int4-g64-with-int8-mtp` (372GB; use gs64, NOT
  per-row int4) or `Justvugg/GLM-5.3-colibri-int4-g64`.
- Run: `COLI_MODEL=/nvme/glm52_i4 ./coli chat|serve|web|plan|doctor|tune`.
- Build per model: `make -C c <glm|inkling|kimi_k3|deepseek-v4|deepseek_v41|qwen38|qwen36|olmoe>`.

## Vulkan backend (AMD iGPU)
Opt-in: `make glm VK=1` (libvulkan + glslc), env `COLI_VULKAN=1 COLI_VK_DENSE=1
COLI_VK_ATTN=1`. Runs decode compute on ANY Vulkan 1.2 GPU via Mesa/RADV (incl AMD cards
ROCm dropped). Discrete cards need ReBAR; unified-memory APUs (680M/780M) unaffected.
iGPU compute (12-16 CU) is weak — expect a small bump, not the RX 9070's 1.7-1.8 tok/s.

## Lumabri (P2P swarm) — VERIFIED REAL
`JustVugg/lumabri` — "run huge MoE models from a swarm of peers, pure C." Nodes share
storage/compute/replication; a node joins without downloading the model. Matches Brian's
original "network the two Aoostars" intent. Also seen: dyKiU/qvac-lumabri adapter,
Ayni-ai/mesh (swarm + marketplace).

## Key gotchas
- Quant is int4 (group-scaled gs64) — NOT full precision. Dense layers stay bf16/fp8.
  Some models ship native 4-bit (Kimi K3 MXFP4, DeepSeek V4 fp4) — QAT, near-lossless.
- Reads saturate the NVMe (~3-22 GB/s) but writes are near-zero → no endurance worry.
- LPDDR is fine (24GB soldered = "comfortable" for GLM-5.2).
