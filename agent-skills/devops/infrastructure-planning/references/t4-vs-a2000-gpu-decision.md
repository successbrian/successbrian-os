---
title: T4 vs A2000 GPU Decision & Three-Platform Fleet
date: 2026-07-19
session: altair-deepnight
tags: [gpu-selection, fleet-strategy, t4, a2000, mini-pc, egpu, procurement]
---

# T4 vs A2000 for 4U Fleet & Three-Platform Architecture (Jul 19, 2026)

## Decision Context

**Question:** For the 4U rack server fleet (DL380p G8 → R740XD upgrade path), should we populate with Tesla T4 16GB or RTX A2000 12GB for primary GPU inference workloads?

**Validated by:** Gemini deep research (Jul 19 session) + DealsDesk ranking framework (workload_fit 30 weight, P0 GPU inference gate)

## Side-by-Side Comparison

| Factor | Tesla T4 16GB | RTX A2000 12GB | Winner |
|--------|---------------|----------------|--------|
| **Price (Jul 2026 eBay)** | ~$460 | ~$500 | T4 |
| **$/GB VRAM** | **$28.75** | $41.66 | **T4** |
| **VRAM per card** | **16 GB** | 12 GB | **T4** |
| **Total VRAM (8 cards)** | **128 GB** | 96 GB | **T4** |
| **Cooling** | **Passive** (zero fan failures) | Active (fan = failure point) | **T4** |
| **TDP** | 75W | 70W | ~Tie |
| **Form factor** | Single-width, full-height | Single-width, full-height | Tie |
| **Server qualification** | **24/7 rated** | Workstation card | **T4** |
| **32B model threshold** | ✅ Crosses (4-bit ~16-20GB) | ❌ Falls short | **T4** |
| **vLLM throughput** | Higher (more VRAM = larger KV cache) | Lower | **T4** |
| **Resale value** | Strong (hyperscale surplus) | Good | T4 |

## Critical Threshold: 32B Model Support

| Quantization | 32B Model VRAM Need | T4 Fleet (128GB) | A2000 Fleet (96GB) |
|--------------|---------------------|------------------|-------------------|
| FP16 | ~64 GB | ✅ 2 models | ❌ 1.5 models |
| 8-bit | ~32 GB | ✅ 4 models | ✅ 3 models |
| 4-bit (GPTQ/AWQ) | **~16-20 GB** | ✅ **6-8 models** | ❌ **4-5 models** |
| 3-bit | ~12-14 GB | ✅ 9+ models | ✅ 6-7 models |

**T4 fleet crosses the 32B @ 4-bit threshold.** A2000 fleet does not. This is the decisive factor for P0 inference workloads.

## Why A2000 Remains Primary for SFF Workstations

| Constraint | SFF (OptiPlex 7060/7080, EliteDesk 800 G4/G5) |
|------------|-----------------------------------------------|
| **Chassis height** | Low-profile only — T4 is full-height |
| **Power delivery** | 70W max per slot — T4 75W exceeds, A2000 70W fits |
| **Slot width** | Single-slot — both fit |
| **Cooling** | Limited airflow — A2000's active fan designed for this |

**A2000 is the correct choice for SFF.** T4 physically won't fit or will throttle.

## Three-Platform Fleet Architecture (New Jul 19)

| Platform | Role | GPU | CPU / RAM | Target Workloads |
|----------|------|-----|-----------|------------------|
| **4U Rack Servers (DL380p G8 / R740XD)** | Primary GPU compute | **Tesla T4 16GB** (passive, 75W) | Xeon E5-2690 v2 / EPYC 9004, DDR4/5 | vLLM inference, embedding pipelines, batch training |
| **SFF Workstations (OptiPlex 7060/7080, EliteDesk 800 G4/G5)** | Edge inference + CI | **RTX A2000 12GB/6GB** (single-slot, 70W) | i7-8700/9700, DDR4 | Agent hosting, local inference, build runners |
| **OCuLink DDR5 Mini PCs (Aoostar, Beelink, GMKtec) + eGPU Docks** | Modular GPU nodes | **Detachable: RTX 4070/4080/4090, A5000, A6000** | Strix Halo / Lunar Lake, DDR5 SODIMM | Portable GPU compute, A/B testing, rapid provisioning |

## Mini PC + eGPU as Third Pillar

**OCuLink (PCIe 4.0 x4 = 64 GB/s)** provides near-native GPU performance.
- Mini PC = head node (modern CPU, DDR5, low power, ~$500-800)
- eGPU dock with built-in PSU = detachable GPU compute
- Different from 4U fleet and SFF upgrades — this is **modular, portable, upgradable GPU nodes**

**Use cases:**
- Rapid GPU provisioning for burst workloads
- A/B testing different GPU architectures
- Portable inference nodes for edge deployments
- GPU resource sharing across mini PC fleet

## Aug 12 Procurement Window ($800-1000)

| Item | Qty | Est. Cost | Platform | Priority |
|------|-----|-----------|----------|----------|
| Tesla T4 16GB | 2 | ~$920 | 4U (P0 GPU Inference) | **P0 — only P0 unlock this window** |
| DDR4 16GB DIMMs | 6 | ~$150 | X79 fleet completion | P1 |
| NVMe 256GB boot | 2 | ~$67 | New node boot drives | P1 |
| Network (10GbE NICs, cables, switch ports) | — | ~$110 | Fleet networking | P2 |
| **Total** | | **~$1,247** | | (exceeds $800; phase or trim) |

**Procurement gate:** Phase T4 acquisition (2 cards = ~$920) first; defer RAM/network if needed. T4 is the only P0 GPU inference unlock this window.

## Strategic Tags for DealsDesk Ranking

| Tag | Platform | Workload |
|-----|----------|----------|
| `VLLM_GPU_DEPLOY` | 4U | Primary inference |
| `VERITON_GPU_UPGRADE` | SFF | A2000 deployment |
| `B250_GPU_UPGRADE` | SFF | A2000 deployment |
| `X79_BOARD_DEPLOY` | 4U | Fleet completion |
| `X79_CPU_DEPLOY` | 4U | Fleet completion |
| `X79_RAM_DEPLOY` | 4U | DDR4 population |
| `NVME_BOOT_DEPLOY` | All | Boot drive standardization |
| `NETWORK_10GBE` | All | Interconnect |
| `MINI_PC_EGPU_NODE` | Mini PC | Modular GPU pillar |

See `dealsdesk-ecosystem` skill `references/three-platform-fleet-strategy.md` for full fleet context and `references/infra-ranking-system-design.md` for ranking framework.