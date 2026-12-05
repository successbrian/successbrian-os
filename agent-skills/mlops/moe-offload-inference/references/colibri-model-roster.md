> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Colibrì model roster + install/run (verified Sep 16 2026, v1.11.0)

Source of truth: https://github.com/JustVugg/colibri (README) and docs/vulkan.md.

## Per-model disk / RAM (README "What each one needs" table)

| Model | Total / active | Disk (weights) | RAM | GPU |
|---|---|---|---|---|
| OLMoE (AI2) | 7B / 1B | ~7 GB (int8) | 8 GB | not needed |
| GLM-5.2 / 5.3 | 744B / 40B | ~372 GB (int4-gs64) | 16 GB min, 24 GB comfortable | not needed |
| GLM-5.3-Flash (Z.ai) | 321B / 40B | ~195 GB (int4-gs64, BF16 dense) | 25 GB | not needed |
| Inkling (Thinking Machines) | 975B / 41B | ~469 GB (int4 experts, bf16 dense) | 25 GB (int4 dense; ~120 GB without; 15.3 GB via inkling.md tool) | not needed |
| Kimi K3 (Moonshot) | 2.8T / 104B | ~1.6 TB (native MXFP4) | 32 GB+ | not needed |
| DeepSeek V4 Flash | 284B / 13B | ~167 GB (REAP 150B: ~85 GB, 132/256 experts) | 16 GB min, 32 GB comfortable | optional (NVIDIA GTX10+ makes prefill 5-10x) |
| DeepSeek V4.1 Flash | 552B / 16B | ~510 GB (no conversion; 203 GB n-gram stays on disk) | — | optional |
| Qwen3.8-Flash-Next (Alibaba) | 125B + 51B n-gram / 6B | ~185.5 GB (FP8) | 16 GB min, 24 GB comfortable | CPU only |
| Qwen3.6 (Alibaba) | 35B / 3B | ~20 GB (int4-gs64) | 24 GB (full residency) | optional (CUDA VRAM tier: 1.44→10.05 tok/s, 7.0x) |

> A GPU only ever makes it faster. Speed is set by your disk (experts streamed from
> it): ~0.3-2 tok/s CPU streaming, a few tok/s with a fast drive + warm cache.

## Build target per model (`make -C c <target>`)

`glm` (GLM-5.2/5.3) · `glm53` (GLM-5.3-Flash) · `inkling` · `kimi_k3` ·
`deepseek-v4` · `deepseek_v41` · `qwen38` (CPU only) · `qwen36` (`CUDA=1` for VRAM
tier) · `olmoe`.

## Install

Prebuilt release (no compiler): https://github.com/JustVugg/colibri/releases
```bash
mkdir colibri && tar xzf colibri-v1.11.0-linux-x86_64.tar.gz -C colibri && cd colibri
python3 coli info          # engine ready
```
Or from source: `git clone https://github.com/JustVugg/colibri && cd colibri/c && ./setup.sh`
(gcc + OpenMP). `pip install -e .` registers `coli` on PATH (editable, engine in `c/`).

## Get the model

GLM-5.2 reference container (use gs64, NOT per-row int4 — ~9pp worse quality + think
loops): `https://huggingface.co/mastouri/GLM-5.2-colibri-int4-g64-with-int8-mtp` (372 GB).
MTP head MUST be int8 (int4 → 0% draft acceptance).
Other weights: `nbeerbower/Inkling-colibri-int4`, `moonshotai/Kimi-K3` (no conversion),
`puwaer/DeepSeek-V4-Flash-0731-reap-150b` (85 GB), `Kreuzzelg/qwen36-35b-a3b-colibri-i4-gs64`.
Or convert FP8 yourself: `./coli convert --model /nvme/glm52_i4` (resumable, shard by shard).

## Run

```bash
COLI_MODEL=/nvme/glm52_i4 ./coli chat      # TUI
COLI_MODEL=/nvme/glm52_i4 ./coli plan      # inspect VRAM/RAM/disk placement
COLI_MODEL=/nvme/glm52_i4 ./coli doctor    # read-only readiness check (--deep = strict)
COLI_MODEL=/nvme/glm52_i4 ./coli tune      # measure + save fastest safe profile
./coli web  --model /nvme/glm52_i4         # API + dashboard (opens browser)
./coli serve --model /nvme/glm52_i4        # API + dashboard (headless)
```

## Vulkan backend (AMD iGPU / any Vulkan 1.2 GPU)

```bash
cd c && make glm VK=1                       # needs libvulkan + glslc (shaderc)
COLI_VULKAN=1 COLI_VK_DENSE=1 COLI_VK_ATTN=1 \
PIN=<model>/.coli_usage PIN_GB=0 COLI_NO_OMP_TUNE=1 \
./coli run "Hello" --topp 0.7
```
- Works on ANY Vulkan 1.2 ICD with `GL_KHR_shader_subgroup_arithmetic` (Mesa RADV,
  AMDVLK, NVIDIA, Intel ANV) — incl. AMD cards ROCm dropped.
- `COLI_NO_OMP_TUNE=1` is required on multi-core boxes (OMP spin-wait starves async
  I/O: measured CPU expert bandwidth 28→5 GB/s without it).
- Discrete cards need Resizable BAR / SAM. Unified-memory APUs (680M/780M iGPUs) are
  unaffected. Backend degrades to CPU on any failure — a wedged GPU slows, never corrupts.
- Measured on RX 9070 (RDNA4): 1.7-1.8 tok/s GLM-5.2 decode. iGPU (12-16 CU) far less.

## Lumabri (P2P swarm successor)

Repo: https://github.com/JustVugg/lumabri — "Run huge MoE models from a swarm of peers,
with the colibri engine. Pure C." Machines join WITHOUT downloading the model, pulling
activation blocks from peers on demand (shared storage/compute/replication). Also seen:
`dyKiU/qvac-lumabri` (RPC adapter), `Ayni-ai/mesh` (swarm + marketplace, "Colibri + Lumabri
upstream"). Verify by GitHub repo search, not web search.
