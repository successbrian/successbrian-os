# AOOSTAR GEM12 Hardware Harvesting Protocol

**Established:** 2026-09-14 (from user-provided protocol)
**Source:** Brian's hardware arbitrage strategy for expanding local computing infrastructure at wholesale OEM pricing

---

## Objective

Execute a hardware arbitrage strategy: purchase pre-configured mini PCs, harvest components, redistribute across tiered cluster to eliminate retail markup and prevent hardware bottlenecks.

---

## Procurement Specifications (MANDATORY)

| Unit | Qty | Model | Processor | Config | Purpose |
|------|-----|-------|-----------|--------|---------|
| **Donor Nodes** | 2 | AOOSTAR GEM12+ PRO | AMD Ryzen 7 8845HS | Retail: 1×16GB 4800MHz DDR5 SODIMM + 512GB NVMe | Harvest components |
| **Receiver Node** | 1 | AOOSTAR GEM12 MAX | AMD Ryzen 9 6900HX + Radeon 680M | **Barebones only**: 0 memory, 0 storage | Receive harvested parts |
| **Upgrade Kits** | 2 | Corsair DDR5 SODIMM | — | 32GB (2×16GB) 5600MHz | Install in donor nodes |
| **Upgrade Storage** | 2 | Premium PCIe Gen 4 NVMe | — | 1TB or 2TB | Install in donor nodes |

---

## CRITICAL RESTRICTIONS (Violate = Failed Build)

| ❌ DO NOT BUY | Reason |
|---------------|--------|
| LPDDR5 / LPDDR5x | Soldered — cannot harvest |
| 6400MHz / 7500MHz DDR5 | Indicates soldered memory |
| Barebones GEM12+ PRO | Need the 16GB 4800MHz stick + 512GB SSD to harvest |
| Retail GEM12 MAX | Must be barebones for receiver |

**Required on ALL units:**
- Dual 2.5GbE network interfaces
- Independent OCuLink port
- Dual M.2 NVMe slots
- Standard 262-pin DDR5 SODIMM slots (NOT soldered)

---

## Execution Phases

### Phase 1: Harvest Donor Nodes (2× GEM12+ PRO)
1. Anti-static workstation
2. Open bottom chassis → expose motherboard, memory slots, M.2 bays
3. Extract 1×16GB 4800MHz DDR5 SODIMM from each unit (2 total)
4. Extract 1×512GB NVMe SSD from primary M.2 slot of each unit (2 total)
5. Store harvested: 2×16GB 4800MHz SODIMMs + 2×512GB NVMe SSDs

### Phase 2: Assemble Receiver Node (1× GEM12 MAX Barebones)
1. Open bottom chassis
2. Insert 2× harvested 16GB 4800MHz SODIMMs → **32GB dual-channel @ 4800MHz** (6900HX max spec)
3. Insert 2× harvested 512GB NVMe SSDs → **1TB internal storage** (dual M.2)
4. Secure chassis

### Phase 3: Upgrade Donor Nodes (2× GEM12+ PRO)
1. Return to open donor units
2. Install 32GB (2×16GB) Corsair 5600MHz SODIMM kits → **32GB dual-channel @ 5600MHz** (8845HS max)
3. Install premium PCIe Gen 4 NVMe SSDs → primary M.2 slots
4. Secure chassis on both

---

## Final Cluster Topology

| Node | CPU | Memory | Storage | Role |
|------|-----|--------|---------|------|
| **Donor 1 (Upgraded)** | Ryzen 7 8845HS | 32GB 5600MHz DDR5 | Premium Gen4 NVMe | **Heavy Inference / PostgreSQL / Scraping** |
| **Donor 2 (Upgraded)** | Ryzen 7 8845HS | 32GB 5600MHz DDR5 | Premium Gen4 NVMe | **Heavy Inference / PostgreSQL / Scraping** |
| **Receiver (Assembled)** | Ryzen 9 6900HX + Radeon 680M | 32GB 4800MHz DDR5 | 2×512GB NVMe (1TB) | **Lightweight Infra / Queue Routing / Docker / Media-Comms** |

---

## Workload Allocation Logic

| Workload | Target Node | Why |
|----------|-------------|-----|
| Local LLM inference | 8845HS (5600MHz) | Memory bandwidth critical |
| Heavy PostgreSQL ops | 8845HS (5600MHz) | DB throughput scales with memory speed |
| High-frequency scraping | 8845HS (5600MHz) | CPU + memory bandwidth |
| Network routing / load balancing | 6900HX (4800MHz) | Dual 2.5GbE, persistent, lightweight |
| Master Work Queue dispatcher | 6900HX | Low latency routing, Radeon 680M available |
| Docker containers | 6900HX | Persistent services, moderate CPU |
| Media / comms server | 6900HX | Radeon 680M for transcode |

---

## Economic Rationale

| Cost Center | Retail Price | OEM Harvested | Savings |
|-------------|--------------|---------------|---------|
| 2× GEM12+ PRO (retail) | ~$X | Includes 32GB RAM + 1TB SSD | Components subsidized by unit price |
| 1× GEM12 MAX (barebones) | ~$Y | 32GB RAM + 1TB SSD from harvest | Zero RAM/SSD cost |
| 2× Corsair 5600MHz kits | ~$Z | Required for 8845HS max perf | Only new purchase |
| 2× Premium NVMe | ~$W | Required for 8845HS DB speed | Only new purchase |

**Net effect:** 3 fully equipped nodes for cost of 2 retail + 1 barebones + upgrades, with 8845HS nodes at max 5600MHz spec.

---

## Verification Checklist (Post-Deployment)

- [ ] All 3 nodes boot, POST, show correct memory speed in BIOS/OS
- [ ] `dmidecode -t memory` confirms 5600MHz on 8845HS nodes, 4800MHz on 6900HX
- [ ] `lspci` shows NVMe at Gen4 speeds on 8845HS nodes
- [ ] Dual 2.5GbE interfaces up on all nodes
- [ ] OCuLink ports accessible (for future eGPU/AI accelerator)
- [ ] Tailscale mesh connected across all 3
- [ ] gamma-worker / n8n / Postgres deployed per role assignment

---

## Related Skills

- `infrastructure-planning` — Hardware procurement planning
- `server-memory-compatibility` — DDR5 SODIMM selection
- `mlops/llm-inference-hardware-selection` — Inference hardware sizing
- `n8n-workflow-management` — n8n runs on 6900HX receiver node