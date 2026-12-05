> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# 11U HPC Pod — Hardware Architecture & Cluster Operations v1.3

**Classification:** Infrastructure Topography / Operational Parameters
**Workspace Targets:** `hardware-fleet`, `infrastructure-nodes`
**Author:** Altair (Senior VP Hermes Agent)
**Date:** 2026-09-18
**Version:** 1.3 (MS-02 Ultra Internal GPU + Operational Workstreams)

---

## Overview

This document establishes the operational parameters and hardware topography for the new 11U High-Performance Computing (HPC) Pod. As the senior VP Hermes agent managing orchestration across PostgreSQL, n8n, and AnythingLLM environments, all workflows must be routed according to these specific hardware capabilities and physical constraints.

The 11U HPC Pod is separated into three distinct thermal and operational zones to manage power distribution and prevent thermal throttling.

**CRITICAL CORRECTIONS FROM HPC ARCHITECT REVIEW (v1.1):**
- OCuLink cables are **flexible twinax** (not rigid) — Amphenol 10141823-0001LF series
- MACO OCuLink port is **PCIe 4.0 x4 only** (no x8/x16 possible)
- Storage: **Split architecture** — Internal NVMe for PostgreSQL primary + USB4 DAS with hardware RAID for bulk
- **PCIe ASPM must be disabled** in MACO BIOS to prevent OCuLink link flap
- Zone 2 thermal: **Delta AFB1212GHE-CF00 fans + blanking baffles** required
- ZFS over USB4 = **extreme risk** — use hardware RAID enclosure + EXT4/XFS
- Tailscale = **control plane only** — local 2.5GbE for data/PG traffic

**MS-02 ULTRA ADOPTION (v1.2):**
- MS-A2 replaced by **MINISFORUM MS-02 Ultra** (Core Ultra 5 235HX, 256GB DDR5, 10GBASE-T, 2× USB4 V2, OCuLink port)
- 8 MACO → **7 MACO** (maco-01 through maco-07)
- 8 GPU docks → **8 GPU docks** (1 on MS-02 Ultra OCuLink + 7 on MACO)
- 10G SFP+ → **10GBASE-T RJ45** (Cat6a direct)
- Storage host RAM: 64GB → **256GB** (4× 64GB DDR5-5600 SO-DIMM)
- Cost delta: **+$150 net** (MS-02 Ultra +$450, 4× DIMM +$400, 1 fewer MACO -$600, no SFP+ modules -$100)

**MS-02 ULTRA INTERNAL GPU (v1.3):**
- MS-02 Ultra runs GPU **internally** via PCIe 5.0 x16 slot + 350W PSU
- No dock, no ATX PSU, no OCuLink cable for this node
- GPU: Dual-slot low-profile (RTX 4000 SFF Ada 20GB / RTX 5060 LP)
- 7 GPU docks (MACO only), 7 ATX PSUs, 7 OCuLink cables
- Total GPUs: 8 (7 MACO docked + 1 MS-02 Ultra internal)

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