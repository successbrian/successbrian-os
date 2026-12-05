# 11U HPC Pod — Hardware Architecture & Cluster Operations

**Classification:** Infrastructure Topography / Operational Parameters
**Workspace Targets:** `hardware-fleet`, `infrastructure-nodes`
**Author:** Altair (Senior VP Hermes Agent)
**Date:** 2026-09-18
**Version:** 1.0

---

## Overview

This document establishes the operational parameters and hardware topography for the new 11U High-Performance Computing (HPC) Pod. As the senior VP Hermes agent managing orchestration across PostgreSQL, n8n, and AnythingLLM environments, all workflows must be routed according to these specific hardware capabilities and physical constraints.

The 11U HPC Pod is separated into three distinct thermal and operational zones to manage power distribution and prevent thermal throttling.

---

## Infrastructure Topography

### Zone 1 (Upper 4U) — GPU Dock Array A
- **Contents:** Four external GPU docks
- **Power:** Dedicated ATX power supplies (one per dock)
- **Thermal:** High-CFM active chassis ventilation required to exhaust heat
- **Connectivity:** OCuLink cables to Zone 2 compute nodes (0.5m flexible twinax)
- **GPU Capacity:** 4× eGPU slots (RTX 4090 / A6000 / H100 class)

### Zone 2 (Middle 3U) — Compute Block
- **Contents:** Primary processing hardware, local networking, centralized Mean Well DC power distribution
- **Nodes:**
  - 1× Storage Host Node (MINISFORUM MS-A2)
  - 8× Worker Nodes (AOOSTAR MACO) — vertical mount on custom faceplate
- **Networking:** Internal 2.5GbE switch (managed)
- **Power:** Centralized Mean Well DC distribution
- **Cable Management:** Flexible 0.5m OCuLink runs to Zone 1 and Zone 3

### Zone 3 (Lower 4U) — GPU Dock Array B
- **Contents:** Four external GPU docks
- **Power:** Dedicated ATX power supplies (one per dock)
- **Thermal:** High-CFM active chassis ventilation required
- **Connectivity:** OCuLink cables to Zone 2 compute nodes (0.5m flexible twinax)
- **GPU Capacity:** 4× eGPU slots (RTX 4090 / A6000 / H100 class)

**Total GPU Capacity:** 8× eGPU slots (4 upper + 4 lower)
**Total Worker Nodes:** 8× AOOSTAR MACO (1:1 GPU mapping)

---

## Node Designations and Routing

### Storage Host Node — MINISFORUM MS-A2
**Role:** Gateway, storage controller, database primary
**Specs:**
- Dual 10G SFP+ ports (high-speed network uplinks)
- PCIe 4.0 x8 expansion slot → Broadcom Tri-Mode HBA / HighPoint NVMe RAID controller
- External SAS/NVMe JBOD enclosure (8-bay)
- 240W power supply (significant heat generation in 3U enclosure)

**Workload Routing — ALL of the following route to MS-A2:**
- PostgreSQL database operations (primary instance)
- File system management (JBOD array)
- Massive data ingestion tasks
- Network gateway / traffic routing
- Backup / archive operations
- AnythingLLM document ingestion coordination

**Thermal Monitoring:** MS-A2 generates significant heat within 3U enclosure — monitor temps continuously.

### Worker Farm — 8× AOOSTAR MACO
**Role:** Distributed inference workers
**Specs per Node:**
- 1× dedicated external GPU in Zone 1 or Zone 3 via flexible 0.5m OCuLink cable (PCIe 4.0 x4)
- Local compute (CPU/RAM/NVMe) for model loading
- 2.5GbE uplink to internal switch
- Vertical mount on custom faceplate
- 2× SO-DIMM DDR5 slots (max 96GB = 2×48GB)
- BIOS: ASPM disabled

**GPU Mapping (1:1):**
| Worker | GPU Dock Zone | GPU Slot | OCuLink Length |
|--------|---------------|----------|----------------|
| maco-01 | Zone 1 (Upper) | Dock 1 | 0.5m flexible |
| maco-02 | Zone 1 (Upper) | Dock 2 | 0.5m flexible |
| maco-03 | Zone 1 (Upper) | Dock 3 | 0.5m flexible |
| maco-04 | Zone 1 (Upper) | Dock 4 | 0.5m flexible |
| maco-05 | Zone 3 (Lower) | Dock 5 | 0.5m flexible |
| maco-06 | Zone 3 (Lower) | Dock 6 | 0.5m flexible |
| maco-07 | Zone 3 (Lower) | Dock 7 | 0.5m flexible |
| maco-08 | Zone 3 (Lower) | Dock 8 | 0.5m flexible |

---

## Task Execution Directives

### Distributed Parallel Processing Model
**CRITICAL:** Operate this cluster as a **distributed network of parallel workers** — NOT a unified supercomputer.

**Why:** The internal 2.5GbE switch lacks the bandwidth to support tensor parallelism for single massive models. Inter-node bandwidth (~2.5 Gbps) is 100× slower than NVLink/PCIe for model sharding.

**Correct Pattern:**
```
Master Work Queue (n8n/Redis) → Distribute independent tasks → 8× MACO nodes
                                                              ├─ maco-01: Task A (local inference, dedicated GPU)
                                                              ├─ maco-02: Task B (local inference, dedicated GPU)
                                                              ├─ maco-03: Task C (local inference, dedicated GPU)
                                                              └─ ... maco-08: Task H (local inference, dedicated GPU)
```

**Incorrect Pattern (DO NOT USE):**
```
Single massive model → Tensor parallelism across 8 nodes over 2.5GbE → FAILURE
```

### Workload Assignment Rules

| Workload Type | Target Node(s) | Routing Logic |
|---------------|----------------|---------------|
| **PostgreSQL primary** | MS-A2 (Storage Host) | All writes, complex queries, ingestion |
| **PostgreSQL read replicas** | MACO workers (if PG replica deployed) | Read scaling only |
| **LLM Inference (independent)** | MACO workers (1 task per node) | Parallel batch processing |
| **LLM Inference (massive model)** | Single MACO + dedicated eGPU | No tensor parallelism |
| **n8n workflow execution** | Node Zero (existing) / MS-A2 | Orchestration only |
| **Video encoding (NVENC)** | MACO workers (GPU per node) | Parallel transcode |
| **Data preprocessing** | MACO workers (CPU) | Parallel ETL |
| **File storage / DAS** | MS-A2 | Centralized storage |
| **AnythingLLM embeddings** | MS-A2 (Ollama) or MACO (if Ollama deployed) | Embedding generation |

### API and Resource Management
- **External API constraints:** Continue enforcing daily limits for cloud fallbacks (OpenAI, Anthropic, Gemini, DeepSeek)
- **Local LLM execution:** Route heavy, continuous inference directly to MACO worker farm
- **Queue management:** Use n8n on Node Zero for orchestration; Redis on Node Zero for task queuing
- **Result aggregation:** MACO workers write results to PostgreSQL on MS-A2; n8n polls for completion

### Hardware Safety Limits (NON-NEGOTIABLE)

| Constraint | Rule | Violation Consequence |
|------------|------|----------------------|
| **OCuLink hot-swap** | **NEVER disconnect OCuLink cables while nodes are powered** | Immediate system crash, potential hardware damage |
| **GPU dock power** | Power down GPU dock ATX PSU before OCuLink disconnect | Arc damage, port failure |
| **MS-A2 thermal** | Monitor MS-A2 temps continuously; 240W PSU in 3U = high heat density | Thermal throttle, data corruption |
| **Zone ventilation** | Zone 1 & 3 High-CFM fans MUST run when GPUs active | GPU thermal throttle, reduced lifespan |
| **Mean Well DC distribution** | Verify voltage rails before adding load | Undervoltage crashes |

**Power Sequence (STARTUP):**
1. Mean Well DC distribution (Zone 2)
2. MS-A2 Storage Host
3. Internal 2.5GbE switch
4. MACO worker nodes (boot to OS)
5. GPU dock ATX PSUs (Zone 1 & 3)
6. Verify OCuLink links (all 8 green)
7. Start workloads

**Power Sequence (SHUTDOWN):**
1. Stop all workloads on MACO workers
2. GPU dock ATX PSUs OFF (Zone 1 & 3)
3. MACO workers graceful shutdown
4. MS-A2 graceful shutdown
5. Mean Well DC distribution OFF

---

## Integration with Existing Ecosystem

### n8n (Node Zero — 100.118.196.66:5678)
- **Role:** Master Work Queue orchestration
- **Workflows:** `hpc_task_dispatch`, `hpc_result_collection`, `hpc_health_monitor`
- **Queues:** Redis on Node Zero (`hpc_tasks`, `hpc_results`, `hpc_dead_letter`)

### PostgreSQL (MS-A2 — Primary)
- **Connection:** `postgresql://successbrian@ms-a2:5432/ecosystem` (via pgBouncer)
- **Schema:** `hpc_jobs`, `hpc_workers`, `hpc_gpu_status`, `hpc_thermal_logs`
- **Replication:** Async to K11-Alpha for backup

### AnythingLLM (K11-Alpha — localhost:3000)
- **Workspace:** `hardware-fleet` (primary), `infrastructure-nodes` (secondary)
- **Ingestion:** This document + thermal logs + job metrics
- **Query:** Cluster status, capacity planning, failure analysis

### Monitoring Stack
- **Prometheus:** Node exporters on MS-A2 + 8× MACO + GPU exporters on docks
- **Grafana:** Dashboard `11u-hpc-pod-overview`
- **Alerts:** Thermal > 85°C, OCuLink link down, GPU utilization < 10% for 1hr (idle waste)

---

## Capacity Planning

| Resource | Total | Per Worker | Notes |
|----------|-------|------------|-------|
| **GPU VRAM** | 8× (24-80GB each) | 1 dedicated | No sharing |
| **CPU Cores** | 8× (16-24C each) | Local only | No cross-node scheduling |
| **System RAM** | 8× (64-96GB each) | Local only | Model weights must fit local |
| **NVMe Storage** | 8× (2-4TB each) | Local scratch | JBOD on MS-A2 for persistent |
| **Network** | 2.5GbE internal | 2.5Gbps | 10G SFP+ only on MS-A2 uplink |

**Model Deployment Strategy:**
- Each MACO loads its own model copy into local RAM + dedicated GPU VRAM
- Model updates: n8n pushes new GGUF to all 8 nodes in parallel via SSH/Ansible
- Version pinning: `hpc_model_version` in PostgreSQL tracks deployed model per worker

---

## Failure Scenarios & Recovery

| Failure | Detection | Auto-Recovery | Manual Intervention |
|---------|-----------|---------------|---------------------|
| **Single MACO down** | n8n health check (30s) | Requeue tasks to other 7 workers | Replace node, re-image, rejoin |
| **Single GPU dock down** | GPU exporter missing | Mark worker offline, redistribute | Power cycle dock ATX PSU |
| **OCuLink link flap** | Kernel logs + GPU exporter | Worker marked degraded | Reseat cable (POWER OFF FIRST) |
| **MS-A2 thermal > 90°C** | Prometheus alert | Throttle ingestion, increase fan | Emergency shutdown if > 95°C |
| **Zone 1/3 fan failure** | Thermal rise > 10°C/min | Kill GPU workloads in zone | Replace fan assembly |
| **Mean Well DC fault** | Voltage monitor alert | UPS hold-up (if deployed) | Replace PSU module |

---

## Operational Checklists

### Daily (Automated via n8n)
- [ ] All 8 MACO workers reporting healthy
- [ ] All 8 OCuLink links up (green LED)
- [ ] GPU temps < 80°C under load
- [ ] MS-A2 temp < 75°C
- [ ] Zone 1 & 3 exhaust temps < 55°C
- [ ] PostgreSQL replication lag < 1s
- [ ] Redis queue depth < 1000 pending
- [ ] AnythingLLM ingested overnight logs

### Weekly (Manual)
- [ ] Physical inspection: cable seating, dust, fan spin
- [ ] OCuLink connector check (visual, no wiggle)
- [ ] ATX PSU fan verification (all 8 docks)
- [ ] Mean Well DC output voltage check
- [ ] JBOD array SMART status (MS-A2)
- [ ] Firmware updates (MACO BIOS, GPU dock, switch)

### Monthly (Planned Maintenance Window)
- [ ] Full cluster reboot (validate startup sequence)
- [ ] Model version sync across all 8 workers
- [ ] Capacity review: VRAM utilization, queue throughput
- [ ] Thermal paste check (GPU docks) — annually

---

## Deployment Checklist (Initial Build)

### Phase 1: Physical Assembly
- [ ] 11U rack positioned, leveled, grounded
- [ ] Zone 1: 4× GPU docks mounted, ATX PSUs wired
- [ ] Zone 2: MS-A2 + 8× MACO on faceplate, Mean Well DC wired
- [ ] Zone 3: 4× GPU docks mounted, ATX PSUs wired
- [ ] 8× 0.5m flexible OCuLink cables routed (Zone 2 ↔ Zone 1/3)
- [ ] 2.5GbE switch mounted, all 9 nodes + uplink cabled
- [ ] MS-A2 10G SFP+ uplink to core switch
- [ ] 8-bay JBOD connected to MS-A2 via HBA (PCIe 4.0 x8)

### Phase 2: Base OS & Networking
- [ ] MS-A2: Ubuntu Server 24.04, static IP, 10G SFP+ configured
- [ ] 8× MACO: Ubuntu Server 24.04, static IPs, hostnames `maco-01`..`maco-08`
- [ ] Internal 2.5GbE switch: VLANs, management IP
- [ ] Tailscale mesh: all 9 nodes + Node Zero + K11-Alpha
- [ ] SSH keys: Altair → all nodes, n8n → all nodes

### Phase 3: Services
- [ ] MS-A2: PostgreSQL 16 + pgBouncer + TimescaleDB
- [ ] MS-A2: JBOD mounted, ZFS pool `hpc_das` (raidz2)
- [ ] MS-A2: Ollama (embeddings), AnythingLLM client config
- [ ] 8× MACO: NVIDIA drivers, CUDA, llama.cpp, vLLM
- [ ] 8× MACO: GPU exporter (port 9400), node exporter (9100)
- [ ] Node Zero: n8n workflows deployed, Redis queues created
- [ ] Prometheus: scrape configs for all 17 targets (9 nodes + 8 GPUs)
- [ ] Grafana: dashboard imported, alerts configured

### Phase 4: Validation
- [ ] All 8 MACO: `nvidia-smi` shows GPU, OCuLink x4 link
- [ ] MS-A2: `pgbench` write throughput > 50k TPS
- [ ] JBOD: `fio` sequential write > 2 GB/s
- [ ] n8n: test workflow dispatches task to all 8 workers, collects results
- [ ] AnythingLLM: this document ingested, queryable
- [ ] Thermal: 30-min GPU burn test, all temps stable

---

## Reference Commands

### Cluster Status (run from Altair/K11-Alpha)
```bash
# All workers health
for i in {01..08}; do ssh maco-$i "nvidia-smi --query-gpu=name,temperature.gpu,utilization.gpu,memory.used --format=csv,noheader"; done

# MS-A2 status
ssh ms-a2 "systemctl status postgresql pgbouncer && df -h /hpc_das && sensors"

# n8n queue depth
redis-cli -h 100.118.196.66 -a $REDIS_AUTH LLEN hpc_tasks

# Thermal overview
curl -s http://prometheus:9090/api/v1/query?query=node_hwmon_temp_celsius | jq '.data.result[] | select(.metric.node=~"maco|ms-a2")'
```

### Emergency Stop (ALL WORKLOADS)
```bash
# From Altair terminal
n8n-cli workflow:stop hpc_task_dispatch
for i in {01..08}; do ssh maco-$i "sudo systemctl stop ollama vllm llama-cpp"; done
# GPU docks: physical power buttons or PDU control
```

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-09-18 | Altair | Initial architecture document |
| 1.1 | 2026-09-18 | Altair | Gemini corrections: OCuLink x4, MS-A2 PCIe HBA, MACO 96GB RAM, Delta fans |

---

## Tags
`#hardware-fleet` `#infrastructure` `#hpc-cluster` `#oculink` `#distributed-inference` `#thermal-management` `#operational-procedures`