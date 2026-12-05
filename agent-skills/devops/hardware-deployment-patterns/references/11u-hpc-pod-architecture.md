# 11U HPC Pod — Architecture Reference

Created: 2026-09-18 | Version: 1.1

## MACO Worker Specs
| Spec | Value |
|------|-------|
| CPU | Ryzen 7 6850H (8C/16T Zen 3+) |
| RAM | 24GB LPDDR5-6400 (SOLDIERED) |
| OCuLink | PCIe 4.0 x4 (x4 ONLY) |
| NVMe | 3× M.2 2280 |
| Network | 2× 2.5GbE |
| iGPU | Radeon 680M (VCN 3.1) |

## Critical Corrections (HPC Architect Review)
1. OCuLink cables: NO rigid — Amphenol 10141823-0001LF flexible twinax
2. MS-A2 USB-C = 10Gbps only — use PCIe x8 HBA for PG primary
3. PCIe ASPM DISABLED in MACO BIOS — prevents OCuLink flap
4. ZFS over USB4 = extreme risk — HW RAID + EXT4/XFS
5. Pipeline parallelism 2.5GbE = hopeless
6. Models MUST fit in eGPU VRAM
7. Tailscale = control plane only

## Thermal
- 3× Delta AFB1212GHE-CF00 fans push-pull
- Blanking baffles MANDATORY
- ~380 CFM for 1.2kW

## Key Parts
| Item | Part # | Qty | Price |
|------|--------|-----|-------|
| OCuLink twinax | Amphenol 10141823-0001LF | 8 | ~$960 |
| PDU | APC AP7900B | 1 | ~$550 |
| Fans | Delta AFB1212GHE-CF00 | 3 | ~$165 |
| HBA | Broadcom MegaRAID 9560-24i | 1 | ~$350 |

## Power Sequences
Startup: Mean Well → MS-A2 → Switch → MACO → GPU docks → verify OCuLink → start
Shutdown: Stop workloads → GPU PSUs off → MACO → MS-A2 → Mean Well

## Model Fit by eGPU VRAM
| VRAM | Models |
|------|--------|
| 24GB | Penny×2, Qwen 7B×3-4, Gemma 9B×3, Llama 8B×3, Phi-3 14B×2 |
| 48GB | Mixtral 8x7B, DeepSeek-R1 14B/32B |
