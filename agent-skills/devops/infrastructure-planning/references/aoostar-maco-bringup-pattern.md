# Aoostar MACO Bring-Up Documentation Pattern (Aug 22, 2026)

## Two-Document Pattern for Hardware Arrivals

Following the established Hardware Documentation Workflow (Jul 19, 2026), every hardware arrival gets two linked documents in the Hardware Fleet workspace (ID 9).

## Aoostar MACO — Edge Inference Nodes (2 Units)

### Document 1: Hardware Inbound Log
**File:** `AOOSTAR_MACO_HARDWARE_INBOUND_2026-08-22.md`

Contains:
- Purchase details (source, price, order date, tracking, seller)
- Confirmed specs (CPU, iGPU, RAM, storage, network, OCuLink, video, USB, power, TDP modes, BIOS VRAM)
- Role in fleet (Node 1: aoostar-maco-1, Node 2: aoostar-maco-2)
- Inventory compatibility notes (OCuLink for eGPU, dual 2.5GbE, LPDDR5X soldered, USB4, TDP switch)
- Phase 1 role: Local LLM inference (penny cluster nodes 3-4)
- Phase 2+ repurpose plan (eGPU, USB4 storage, 10GbE)
- Bring-up script location
- Verification targets (tokens/sec, API latency, power draw, thermals)

### Document 2: Bring-Up Checklist
**File:** `AOOSTAR_MACO_BRINGUP_CHECKLIST.md`

Contains step-by-step procedure:
1. Physical inventory (per unit)
2. OOB management (N/A for mini PCs)
3. Hardware validation via Ubuntu Live (lscpu, lspci, dmidecode, ip link, amdgpu driver)
4. OS install (Ubuntu 24.04 LTS Server, hostname, user, SSH, LVM)
5. **BIOS Configuration (Critical):**
   - UMA Frame Buffer: 16GB or 32GB (max for 780M)
   - TDP Mode: Performance (65-70W)
   - PCIe Gen: Auto/Gen 4
   - Above 4G Decoding: Enabled
   - Re-size BAR: Enabled
   - Wake on LAN: Enabled
   - Power On After Power Loss: Always On
6. Run Bring-Up Script: `sudo bash aoostar_maco_bringup.sh <1|2>`
7. Post-Reboot Verification (models, inference, GPU, Tailscale, Ollama API, A2A)
8. Baseline Benchmarks (sysbench, mbw, fio, iperf3, inference tokens/sec)
9. Monitoring Setup (node-exporter, Grafana dashboards)
10. Document Results (update inbound log with benchmarks, power, thermals, status)

### Automated Bring-Up Script
**File:** `aoostar_maco_bringup.sh`

Run on each unit after Ubuntu install:
```bash
scp aoostar_maco_bringup.sh successbrian@aoostar-maco-1:
scp aoostar_maco_bringup.sh successbrian@aoostar-maco-2:

ssh successbrian@aoostar-maco-1 "sudo bash aoostar_maco_bringup.sh 1"
ssh successbrian@aoostar-maco-2 "sudo bash aoostar_maco_bringup.sh 2"
```

Script does:
1. Sets hostname (`aoostar-maco-1` / `aoostar-maco-2`)
2. Installs base packages + Docker + Ollama
3. Pulls models: qwen2.5:7b, glm4:9b, gemma4:12b, llama3.3:70b-q4, nomic-embed-text
4. Configures Ollama for AMD ROCm (780M) with HSA_OVERRIDE_GFX_VERSION=10.3.0
5. Installs Tailscale with tags: `tag:aoostar,tag:edge-inference,tag:780m`
6. Configures AMD GPU kernel parameters
7. Creates Hermes profile with OpenRouter fallback chain
8. Creates systemd service for Hermes gateway
9. Reboots to apply kernel parameters

### Fleet Registration

Added to `inv_builds` table:
```sql
INSERT INTO inv_builds (build_name, status, spec_json, assigned_workloads, is_active_utility, missing_components, notes, build_stage)
VALUES ('aoostar-maco-1', 'PENDING_INSTALL', <spec_json>, <workloads>, true, <missing>, <notes>, 'PENDING_INSTALL');
```

Both nodes registered as nodes 28-29 in the ecosystem fleet.

### Role in Penny Cluster

| Node | Models | Capacity |
|------|--------|----------|
| aoostar-maco-1 | penny (qwen2.5:7b), glm4:9b, gemma4:12b, llama3.3:70b-q4 | 1-2 penny instances |
| aoostar-maco-2 | penny (qwen2.5:7b), glm4:9b, gemma4:12b, llama3.3:70b-q4 | 1-2 penny instances |

Combined with K11-Alpha/Bravo: 4 nodes × 2 penny = 8 concurrent penny workers (~240-480 tokens/sec aggregate).

### Missing Components (Tracked in DB)
- 1TB+ NVMe SSD × 2
- Ubuntu 24.04 install × 2
- Tailscale mesh join × 2
- Hermes gateway service × 2