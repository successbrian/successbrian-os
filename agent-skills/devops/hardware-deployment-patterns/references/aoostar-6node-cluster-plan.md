# Aoostar24-680m 6-Node MACO Cluster Plan (Sep 2026)

## Overview
6× Aoostar24-680m-a/b nodes forming a dual-mode inference cluster:
- **Mode 1 (Default):** 12-worker data-parallel Penny (Qwen2.5-7B-Q6_K) cluster — 720 tasks/hr
- **Mode 2 (Batch):** 96 GB VRAM pool for Atlas (Qwen2.5-72B-Q6_K) via distllama — 2.5–4 tok/s

## Hardware Specification (per node)
| Component | Spec |
|-----------|------|
| CPU | AMD Ryzen 7 6850H (8C/16T, Zen 3+, up to 4.7 GHz) |
| iGPU | Radeon 680M (12 CUs, RDNA 2, 2.4 GHz) |
| VRAM/UMA | 16 GB allocated (from 24 GB LPDDR5X-6400 soldered) |
| RAM | 24 GB LPDDR5X-6400 (soldered, non-upgradeable) |
| Storage | 1× M.2 2280 NVMe (1 TB OS + models), 2× empty M.2 slots |
| Network | 2× 2.5 GbE (Intel I226-V) + 2× USB4 40 Gbps |
| OCuLink | 1× SFF-8612 PCIe 4.0×4 (reserved for future eGPU) |
| Power | 120 W DC brick |
| TDP Mode | Performance (65-70 W) locked in BIOS + PBO Curve Optimizer: -15 all-core |
| CPU Governor | ondemand via cpupower |

## Cluster Topology
- **Switch:** 8-port 10 GbE unmanaged (Netgear XS708E or TP-Link TL-SX1008)
- **Node A (main):** aoostar24-680m-a — runs distllama main, Penny workers 1-2
- **Nodes B-F (workers):** aoostar24-680m-b through -f — run rllama workers, Penny workers 1-2
- **All nodes:** Tailscale mesh, same subnet, PostgreSQL on K11-Alpha

## Software Stack
- **OS:** Ubuntu 24.04 LTS Server minimal (no GUI, no snap, no unattended-upgrades)
- **Drivers:** rocm-hip-sdk + linux-firmware
- **llama.cpp:** HIP backend, target gfx1031 (Radeon 680M), built from source
- **Penny model:** Qwen2.5-7B-Instruct-Q6_K.gguf (~6.5 GB) — on all 6 nodes
- **Atlas model:** Qwen2.5-72B-Instruct-Q6_K.gguf (~60 GB) — on node A only
- **distllama/rllama:** From distributed-llama repo (https://github.com/b4rtaz/distributed-llama)

## Mode 1: Penny 7B Data-Parallel (Default)
- 12 workers (2 per node) on ports 11434-11455
- All pull from `ecosystem_central.penny_task_queue` via `FOR UPDATE SKIP LOCKED`
- Each worker: `--n-gpu-layers 999 --ctx 8192 --batch 512 --parallel 2 --cont-batching --cache-type-k/v q4_0 --load-mode mmap`
- Target: ~60 tasks/hr/worker = 720 tasks/hr aggregate

## Mode 2: Atlas 70B Model-Parallel (Batch)
- **Trigger:** Weekly cron (Sat 2am) or on-demand
- **Prereq:** Stop all 12 Penny workers (`systemctl stop penny-8k-worker-*` on all 6 nodes)
- **Main (node A):** `distllama --model /opt/penny/models/Qwen2.5-72B-Instruct-Q6_K.gguf --tokenize -t 2 --ctx 4096 --host 0.0.0.0 --port 11450 --split-mode layer --n-gpu-layers 999 --temp 0.1 --batch 512 --ubatch 512`
- **Workers (B-F):** `rllama --tokenize -t 2 --host <MAIN_TAILSCALE_IP> --n-gpu-layers 999`
- **Throughput:** 2.5-4 tok/s aggregate; 2000-token response = 8-13 minutes
- **Context:** 4096 tokens hard limit (8192 = OOM)
- **Restore:** Kill distllama, restart all Penny workers

## Atlas Exclusive Capabilities (≥95% quality where smaller models fail)
1. Multi-step Lead Reasoning (5+ touchpoints → blocker + action)
2. Complex Schema Enforcement (15+ fields, nested, conditionals)
3. Cross-Source Entity Resolution (property + voter + LinkedIn)
4. Nuanced Lead Tiering (10 tiers: Cold/Warm/Hot/Urgent/Dead/Referral/Partner/Investor/Competitor/Unknown)
5. Sophisticated Scam Pattern Detection (7 classes)
6. New Vertical Schema Teaching (1-shot → 50 valid extractions)
7. Multi-Source MSV Canonicalization (3-5 listings → canonical record)
8. Email Thread Action Extraction (4k context → commitments/objections/next_steps)
9. Competitive Intel Synthesis (10+ sources → battlecard)
10. Financial Estimation from Sparse Data (ARV/rehab/MAO within 10%)

## Cost Estimation
| Item | Qty | Unit | Total |
|------|-----|------|-------|
| Aoostar24-680m-a/b | 6 | $550-650 | $3,300-3,900 |
| 8-port 10 GbE switch | 1 | $250-400 | $250-400 |
| Cat6a cables | 7 | $5-10 | $35-70 |
| **Total** | | | **$3,585-4,370** |

## Operational Constraints
- Mutually exclusive modes — cannot run Penny and Atlas simultaneously
- 45s mode switch downtime
- VRAM alert threshold: 15.5 GB/node
- Auto-failover to Q4_K_M if OOM on Atlas
- Weekly batch window: Sat 2am-6am (4 hours)

## Deployment Checklist
1. Order 6× Aoostar + 8-port 10 GbE switch
2. BIOS: UMA=16GB, TDP=Performance, PBO=-15 all-core
3. Ubuntu 24.04 minimal install on all 6
4. Bloat elimination (scripted)
5. ROCm + llama.cpp build (build once, rsync to all)
6. Model distribution: Penny to all 6, Atlas to node A
7. Systemd services: 12 Penny workers + Atlas rllama@.service on workers B-F
8. Smoke test + 30-min burn-in per node
9. Mode switch test (Penny → Atlas → Penny)
10. Schedule weekly Atlas cron

## Related Files
- `references/distributed-inference-patterns.md` — Model-parallel inference details
- `/home/successbrian/workspace/AOOSTAR_4CLUSTER_PLAN.md` — Full plan with appendices