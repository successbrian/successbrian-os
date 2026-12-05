---
name: distributed-inference-cluster-architecture
description: Design and operate distributed AI inference clusters.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Distributed AI Inference Cluster Architecture

## When to Use
- Building a new inference cluster from heterogeneous hardware (mini PCs, GPU docks, internal GPUs)
- Documenting architecture for an agent ecosystem with orchestration (n8n/LiteLLM), shared services (Node Echo), and knowledge layer (AnythingLLM)
- Procuring hardware for batch + massive model inference workloads
- Integrating a new compute pod into an existing agent ecosystem

## Core Principles (Non-Negotiable)

### 1. Distributed Parallel, Never Tensor Parallel
**Inter-node bandwidth (2.5-10 Gbps) is 100× slower than NVLink/PCIe.** Never attempt tensor parallelism across nodes.
- Correct: n8n → LiteLLM → least-loaded routing → independent batch tasks per node
- Incorrect: Single model sharded across 8 nodes over 2.5GbE

### 2. Model Weights MUST Fit in VRAM
System RAM (LPDDR5/DDR5) is for OS/driver/KV overflow ONLY. Inference runtime lives on GPU VRAM.
- MACO (24GB LPDDR5 + 24-48GB eGPU): Penny 8k ×2, DeepSeek-R1 14B
- MS-02 Ultra (256GB DDR5 + 20-48GB internal GPU): DeepSeek-R1 32B/70B, Colibri, Kimi k3

### 3. Split Storage Architecture
- **PostgreSQL Primary** → Internal NVMe (low latency, high IOPS, no USB)
- **Bulk Storage** → Hardware RAID enclosure via USB4/Thunderbolt → EXT4/XFS (no ZFS over USB)
- **Local Scratch** → Per-node NVMe (model cache, temp, video)

### 4. Network Segmentation
- **Data VLAN** — Inference traffic (LiteLLM → workers)
- **Storage VLAN** — PostgreSQL, model distribution, backups
- **Mgmt VLAN** — PXE, SSH, monitoring, PDU
- **Tailscale** — Control plane ONLY (Node Zero → workers, agents → LiteLLM)

### 5. API Gateway = LiteLLM on Node Zero
- Normalizes all inference to OpenAI-compatible `/v1/chat/completions`
- Least-loaded routing across heterogeneous workers
- Cost attribution per agent/workstream
- n8n talks to LiteLLM, never directly to workers

---

## Hardware Patterns

### Pattern: Heterogeneous Node Farm (MACO + MS-02 Ultra)
| Node Type | CPU | RAM | GPU | Network | Role |
|-----------|-----|-----|-----|---------|------|
| **MACO** (×7) | R7 6850H 8C/16T | 24GB LPDDR5-6400 | eGPU via OCuLink x4 (RTX 4090/6000 Ada) | 2× 2.5GbE | Batch inference (Penny, MoE) |
| **MS-02 Ultra** (×1) | Core Ultra 5 235HX 14C/20T | 256GB DDR5-5600 | Internal PCIe 5.0 x16 (RTX 4000 SFF Ada) | 10GBASE-T + 2.5GbE | Massive models, PG primary, orchestration |

### GPU Dock Pattern
- External docks (Sonnet Echo Express III-D) with dedicated ATX PSU
- OCuLink 0.5m flexible twinax (Amphenol 10141823-0001LF) — PCIe 4.0 x4 only
- **BIOS: ASPM DISABLED** on all nodes — prevents link flap under transient loads

### Thermal Pattern: 3-Zone 11U Rack
- Zone 1 (4U): 4 GPU docks + ATX PSUs, high-CFM exhaust
- Zone 2 (3U): Compute nodes + switch + Mean Well DC + **3× Delta AFB1212GHE-CF00 push-pull + blanking baffles**
- Zone 3 (4U): 4 GPU docks + ATX PSUs, high-CFM exhaust
- **Blanking baffles mandatory** between Zone 1/3 exhaust and Zone 2 intake

---

## Operational Workloads (4 Workstreams)

| Workstream | Model | Runtime | Target | Routing |
|------------|-------|---------|--------|---------|
| Heavy Cognitive | DeepSeek-R1 32B/70B | `llama.cpp` (CPU RAM offload) | MS-02 Ultra | OpenAI-compatible, streaming |
| Lead Enrichment | Penny (Qwen 2.5 7B Q6, 32k) | `vLLM` (PagedAttention) | 7 MACO ×2 | Batch, high-throughput |
| Vibe Coding | Colibri / Kimi k3 (MoE) | `vLLM` / `SGLang` (MoE kernels) | MACO or MS-02 Ultra | Streaming + batch |
| AEO Content | Penny (warm) | `vLLM` | 2 MACO always hot | Instant response |

---

## Integration with Node Echo (Shared Services Hub)

### PostgreSQL Topology
```
MS-02 Ultra (Primary, internal NVMe) ← PgBouncer (Node Echo) ← Agents
                    ↓ async replication
              K11-Alpha (Backup)
```
- MS-02 Ultra = single writer, `shared_buffers=64GB`, `work_mem=1GB`
- Node Echo PgBouncer pools to MS-02 Ultra via 10GBASE-T direct
- Agents connect to PgBouncer, never direct to primary

### Vector Plane (AnythingLLM + Qdrant)
- AnythingLLM on K11-Alpha (localhost:3000) — 15 workspaces
- Qdrant on Node Echo (external vector store for AnythingLLM)
- 11U Pod agents query AnythingLLM REST API for RAG context
- MS-02 Ultra Ollama generates embeddings → pushes to Qdrant directly (bypass AnythingLLM for speed)

### Model Registry & Secrets
- Single source: PostgreSQL on K11-Alpha (`model_registry` table)
- Columns: `model_name, version, gguf_hash, hf_repo, quantization, target_nodes, deployed_at`
- Secrets: SOPS/age encrypted in git → Ansible decrypts → injects to `.env` on all nodes
- LiteLLM reads model availability from K11-Alpha PG at startup

---

## Deployment Checklist (Phase-Gated)

### Phase 1: Physical
- [ ] 11U rack, grounded, leveled
- [ ] 7 GPU docks + 7 ATX PSUs + 7 Amphenol OCuLink cables
- [ ] MS-02 Ultra + 4× 64GB DDR5-5600 + 4TB NVMe + internal GPU
- [ ] 7 MACO + 21× 2TB NVMe
- [ ] 24-port 2.5GbE switch + 16 Cat6a + 3 Delta AFB1212GHE-CF00 + baffles
- [ ] APC AP7900B PDU + Mean Well RSP-1500-48 ×2

### Phase 2: OS & Network
- [ ] Ubuntu 24.04 on all 8 nodes, static IPs, hostnames
- [ ] VLANs: `vlan10-data`, `vlan20-storage`, `vlan30-mgmt`, MTU 9000
- [ ] Tailscale mesh (control plane only)
- [ ] MS-02 Ultra: dnsmasq (DHCP/TFTP/NFS for PXE on storage VLAN)

### Phase 3: Services
- [ ] MS-02 Ultra: PG 16 + pgBouncer + TimescaleDB on internal NVMe
- [ ] MS-02 Ultra: DAS → hardware RAID → EXT4/XFS
- [ ] MS-02 Ultra: Ollama + Prometheus/Grafana/Loki + snmp_exporter
- [ ] 7 MACO: NVIDIA drivers (headless), CUDA, vLLM, DCGM exporter
- [ ] All nodes: BIOS — ASPM off, PXE on, Above 4G/Resizable BAR on
- [ ] Node Zero: n8n + Redis + LiteLLM (API gateway)

### Phase 4: Validation
- [ ] All 8 GPUs visible, PCIe 4.0 x4 (MACO) / 5.0 x16 (MS-02 Ultra)
- [ ] PG bench > 50k TPS on internal NVMe
- [ ] DAS fio > 2 GB/s on hardware RAID
- [ ] n8n → LiteLLM → all 8 workers → results collected
- [ ] 30-min `gpu-burn` + DCGM, temps stable
- [ ] PXE re-image < 15 min

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| ZFS over USB4 → pool corruption | Hardware RAID enclosure + EXT4/XFS only |
| OCuLink link flap under load | BIOS: PCIe ASPM DISABLED (all nodes) |
| Hot air recirculation Zone 1/3 → Zone 2 | Blanking baffles (steel plates) + Delta high-static fans |
| Model OOM on 48GB GPU with multiple models | vLLM PagedAttention + strict 1 model per GPU |
| PG lockup under concurrent worker writes | MS-02 Ultra internal NVMe only, `work_mem=1GB`, PgBouncer |
| Tailscale latency for PG traffic | 10GBASE-T direct for Storage VLAN, Tailscale control plane only |
| Qdrant/anythingLLM HA gap | Document failure modes: RAG degraded but inference continues |

---

## References
- `references/11u-hpc-pod-architecture-v1.3.md` — Full architecture document
- `references/11u-hpc-pod-bom-v1.1.md` — Procurement BOM with pricing
- `references/node-echo-integration-questions.md` — Gemini review questions for deep integration

---

## Revision History
| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-09-18 | Altair | Initial class-level skill from 11U HPC Pod v1.3 architecture session |