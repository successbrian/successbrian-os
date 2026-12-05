---
name: hpc-cluster-operations
description: Deploy/operate HPC clusters with OCuLink eGPU nodes.
category: infrastructure
tags:
  - hpc
  - oculink
  - distributed-inference
  - thermal-management
  - cluster-operations
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# HPC Cluster Operations

## Scope

This skill covers the full lifecycle of distributed HPC clusters built from commodity/mini-PC nodes with external GPU docks connected via OCuLink. It addresses the unique constraints of this architecture: PCIe lane limitations, thermal zoning, distributed batch inference patterns, and operational safety.

**Not covered:** Tensor parallelism clusters (NVLink/InfiniBand), single-node workstations, cloud HPC.

---

## Architecture Patterns

### Multi-Zone Thermal Design
- **Zone separation** — GPU heat sources (docks) physically separated from compute block
- **Airflow engineering** — Calculate CFM from total TDP + ΔT target; use high-static-pressure fans (Delta AFB/PFR series)
- **Recirculation prevention** — Blanking panels, baffles, front-to-rear flow discipline

### OCuLink eGPU Constraints
| Parameter | Reality |
|-----------|---------|
| **Max link width** | PCIe 4.0 x4 (SFF-8611) on mini-PCs — x8/x16 not available |
| **Cable type** | Flexible twinax only (0.5m); rigid = adapter bridges only |
| **Validated cable** | Amphenol 10141823-0001LF (Gen4 x4, 0.5m) |
| **Inference penalty** | <5% token throughput vs x16; 4× slower model load |
| **Critical BIOS setting** | **Disable ASPM** — prevents link flap under idle/transient load |

### Storage Host Pattern
- **Mini-PC with PCIe slot** → HBA/RAID controller → external JBOD (not USB4)
- **MS-A2 fix** — Uses PCIe 4.0 x8 slot + Broadcom Tri-Mode HBA / HighPoint NVMe RAID
- **USB4/USB-C 10Gbps** — Insufficient for 8-bay NVMe (caps at ~1 GB/s)

### Distributed Batch Inference (Not Tensor Parallel)
- **Interconnect** — 2.5GbE / 10GbE LAN (Tailscale overlay acceptable)
- **Model placement** — Full model copy per worker (must fit in VRAM for performance)
- **Workload routing** — n8n/Redis master queue → independent tasks per worker
- **Pipeline parallelism** — **Not viable** on <100GbE (activation transfer bottleneck)

### Worker Node Sizing
| Component | Constraint |
|-----------|------------|
| **RAM** | SO-DIMM slots limit (typically 2×48GB = 96GB max) |
| **VRAM** | Model weights + KV cache must fit entirely |
| **System RAM ↔ VRAM split** | DDR5 bandwidth (~80 GB/s) bottlenecks offloaded layers |
| **Rule** | If model > VRAM, move to larger GPU — don't rely on system RAM |

---

## Hardware Selection Checklist

### GPU Docks
- Dedicated ATX PSU per dock (no daisy-chain)
- OCuLink SFF-8611 port (PCIe 4.0 x4)
- Active cooling (built-in fans) + zone exhaust

### Compute Nodes (Mini-PCs)
- PCIe 4.0 OCuLink port (SFF-8611)
- 2× SO-DIMM DDR5 slots (48GB modules = 96GB max)
- NVMe slot for OS/scratch
- 2.5GbE NIC minimum
- BIOS: ASPM disable option required

### Power Distribution
- Mean Well RSP/RCP/HRP series with PMBus monitoring
- N+1 redundancy for 1.2kW+ loads
- 12V/24V/48V multi-rail per node requirements

### Network
- Internal managed 2.5GbE switch (VLANs)
- 10G SFP+ uplink from storage host
- Tailscale mesh for cross-site orchestration

---

## Operational Procedures

### Power Sequences
**Startup:** Mean Well → Storage Host → Switch → Workers → GPU Docks → Verify links → Workloads
**Shutdown:** Workloads → GPU Docks → Workers → Storage Host → Mean Well

### Safety Rules (Non-Negotiable)
- **NEVER hot-unplug OCuLink** — kernel panic + hardware damage
- GPU dock ATX PSU OFF before OCuLink disconnect
- Monitor storage host thermal continuously (high heat density in 3U)

### Failure Recovery
| Failure | Auto-Recovery | Manual |
|---------|---------------|--------|
| Worker down | n8n requeue (30s health check) | Re-image, rejoin |
| GPU dock down | Mark worker offline | Power cycle dock PSU |
| OCuLink flap | Worker degraded | Reseat (POWER OFF FIRST) |
| Thermal >90°C | Throttle + alert | Emergency shutdown >95°C |

### Validation Burn-In
1. `llama.cpp` benchmark all 8 workers simultaneously
2. `iperf3` mesh + `redis-benchmark` pub/sub
3. `fio` on JBOD (randread/randwrite) + `pgbench`
4. DCGM `gpu-burn` + thermal soak 4hrs
5. Failure injection: OCuLink pull, PSU kill, thermal trip, network saturation

---

## Reference Files

- `references/11u-hpc-pod-architecture.md` — Full architecture document
- `references/gemini-review-priority1-2.md` — Gemini architect review with corrections
- `references/thermal-calculations.md` — CFM/ΔT math, fan part numbers
- `references/oculink-cable-specs.md` — Vendor parts, signal integrity limits

---

## Related Skills

- `hardware-deployment-patterns` — General procurement/deployment patterns
- `infrastructure-planning` — Research, pricing, planning workflows
- `ecosystem-node-registry` — Node tracking in inv_builds DB
- `anythingllm-ecosystem-integration` — Knowledge ingestion for cluster docs