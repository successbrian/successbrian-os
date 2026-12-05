---
title: Three-Platform Fleet Strategy
date: 2026-07-19
session: altair-deepnight
tags: [fleet-strategy, hardware-procurement, t4-vs-a2000, mini-pc-egpu]
---

# Three-Platform Fleet Strategy (Jul 19, 2026 Decision)

**Decision recorded from Jul 19 deepnight session.** Replaces previous two-platform (4U + SFF) model.

## Platform Architecture

| Platform | Role | GPU | CPU / RAM | Target Workloads |
|----------|------|-----|-----------|------------------|
| **4U Rack Servers (DL380p G8 / R740XD)** | Primary GPU compute | **Tesla T4 16GB** (passive, 75W) | Xeon E5-2690 v2 / EPYC 9004, DDR4/5 | vLLM inference, embedding pipelines, batch training |
| **SFF Workstations (OptiPlex 7060/7080, EliteDesk 800 G4/G5)** | Edge inference + CI | **RTX A2000 12GB/6GB** (single-slot, 70W) | i7-8700/9700, DDR4 | Agent hosting, local inference, build runners |
| **OCuLink DDR5 Mini PCs (Aoostar, Beelink, GMKtec) + eGPU Docks** | Modular GPU nodes | **Detachable: RTX 4070/4080/4090, A5000, A6000** | Strix Halo / Lunar Lake, DDR5 SODIMM | Portable GPU compute, A/B testing, rapid provisioning |

## Why T4 over A2000 for 4U Fleet (Gemini-validated Jul 19)

| Factor | Tesla T4 16GB | RTX A2000 12GB | Winner |
|--------|--------------|----------------|--------|
| **$/GB VRAM** | $28.75 (@ $460) | $41.66 (@ $500) | **T4** |
| **Cooling** | Passive (zero fan failures) | Active (fan = failure point) | **T4** |
| **Total VRAM (8 cards)** | **128 GB** | 96 GB | **T4** |
| **32B model threshold** | ✅ Crosses (4-bit ~16-20GB) | ❌ Falls short | **T4** |
| **Server qualification** | 24/7 rated | Workstation card | **T4** |
| **Density** | 8× single-width in 4U | 8× single-width in 4U | Tie |
| **Power (8 cards)** | 600W | 560W | A2000 (slight) |

**Key insight:** 128GB VRAM fleet crosses the 32B parameter threshold at 4-bit quantization (~16-20GB/model), enabling models like Qwen 2.5 32B, Nemotron 3 Ultra 55B (8-bit), etc. The A2000 fleet at 96GB cannot.

**A2000 remains primary for SFF** — single-slot, 70W, fits low-profile SFF chassis where T4 won't fit.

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

## Aug 12 Procurement Window ($800-1000 Budget)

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

See `infra_ranking.py` weights.yaml for factor weights (workload_fit 30, platform_continuity 15, completeness 10, power_efficiency 15, strategic_unblock 15, risk_adjustment 10, resale_option 5).