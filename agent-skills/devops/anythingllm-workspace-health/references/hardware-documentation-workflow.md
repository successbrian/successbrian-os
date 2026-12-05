# Hardware Documentation Workflow in AnythingLLM

**Created:** July 19, 2026 — DL380p G8 arrival documentation pattern

## Pattern: Two-Document Hardware Arrival Workflow

When new hardware arrives (or is confirmed inbound with specs), create **two documents** in AnythingLLM Workspace 9 (Hardware Fleet):

| Doc | Type | Purpose | Metadata Tags |
|-----|------|---------|---------------|
| 1 | **Inbound Log** | What was ordered, confirmed specs, vendor, price, ETA | `hardware-inbound`, `inbound`, `<model>` |
| 2 | **Bring-Up Checklist** | Step-by-step hardware bring-up, pinned for quick access | `bringup-checklist`, `checklist`, `pinned`, `<model>` |

## Document 1: Inbound Log

**Template:**
```
# Hardware Inbound: <MODEL> — <DATE>

## Order Summary
- **Model:** <exact model>
- **Quantity:** <N>
- **Vendor:** <eBay / xByte / ServerMonkey / etc.>
- **Order Date:** <YYYY-MM-DD>
- **Confirmed Delivery:** <YYYY-MM-DD or "in transit">
- **Price per unit:** $<X>
- **Total:** $<Y>

## Confirmed Specs (from listing/seller)
- **CPU:** <exact model, count, cores/threads>
- **RAM:** <total GB, type (DDR3/DDR4/DDR5), speed, DIMM count>
- **Storage:** <drives: count, type (SATA SSD / NVMe / HDD), size>
- **RAID Controller:** <model, cache, battery status>
- **Network:** <onboard + add-in NICs>
- **GPU Slots:** <PCIe gen, width, power, clearance>
- **PSU:** <count, wattage, redundancy>
- **Form Factor:** <1U/2U/4U, tower, SFF>
- **iLO/iDRAC/IPMI:** <version, dedicated NIC?>
- **Warranty:** <vendor warranty, remaining OEM>

## Inventory Compatibility Notes
- **CPU socket compatibility:** <e.g., LGA 2011 matches E5-2600 v1/v2 spares + X79 boards>
- **RAM compatibility:** <e.g., DDR3 RDIMM matches existing DDR3 pool>
- **GPU clearance:** <measured / spec'd max length>
- **Power budget for GPUs:** <available PCIe power + headroom>

## Phase Plan
| Phase | Goal | Target | Status |
|-------|------|--------|--------|
| 1 | Inventory + iLO setup | Day 0 | ☐ |
| 2 | OS install (Ubuntu 24.04) | Day 1 | ☐ |
| 3 | Firmware/driver baseline | Day 1 | ☐ |
| 4 | CPU inference benchmarks (llama.cpp) | Week 1 | ☐ |
| 5 | GPU inference (if GPUs added) | Phase 2 | ☐ |
| 6 | Production role assignment | TBD | ☐ |

## Related Workspace Docs
- Bring-Up Checklist: `<doc title>` (pinned)
- DealsDesk opportunity: `<opportunity_mine ID>`
- DealsDesk chat reference: `.hermes_history lines <X-Y>`
```

## Document 2: Bring-Up Checklist (Pinned)

**Template:**
```
# <MODEL> Bring-Up Checklist — PINNED

**Status:** NOT STARTED / IN PROGRESS / COMPLETE
**Target Completion:** <date>
**Assigned:** <agent / human>

---

## Phase 0: Pre-Arrival (Remote)
- [ ] Seller provides service tag / serial numbers
- [ ] iLO/iDRAC IP configured (DHCP or static)
- [ ] Firmware baseline captured from vendor specs

## Phase 1: Physical Inventory (Day 0)
- [ ] Unbox, inspect for shipping damage
- [ ] Verify CPU model(s) match order — `lscpu` / iLO
- [ ] Verify RAM: `dmidecode -t memory` — count, speed, type, rank
- [ ] Verify storage: `lsblk`, RAID controller UI — drive count, type, health
- [ ] Verify PCIe slots: `lspci` — GPU slots, NICs, NVMe
- [ ] iLO/iDRAC: set static IP, update firmware, license check
- [ ] BIOS: performance profile, NUMA on, SR-IOV on, virtualization on
- [ ] Label chassis: hostname, asset tag, rack position

## Phase 2: OS Install (Day 1)
- [ ] Ubuntu Server 24.04 LTS — minimal, SSH server
- [ ] Disk layout: root on NVMe/SSD, /data on RAID array
- [ ] Network: static IP, hostname, /etc/hosts
- [ ] SSH keys: deploy from control machine
- [ ] Updates: `apt update && apt upgrade -y && reboot`
- [ ] Drivers: `ubuntu-drivers autoinstall` (if GPU present)
- [ ] Monitoring: `node_exporter`, `nvidia-smi` (if GPU), `ipmi_exporter`

## Phase 3: Firmware / Driver Baseline (Day 1)
- [ ] iLO/iDRAC firmware → latest
- [ ] System BIOS → latest
- [ ] RAID controller firmware → latest
- [ ] NIC firmware → latest
- [ ] GPU driver (if present) → `nvidia-smi` validates

## Phase 4: CPU Inference Benchmarks (Week 1)
- [ ] llama.cpp build: `make -j$(nproc) LLAMA_AVX2=1`
- [ ] Model: Qwen2.5-7B-Q4_K_M (4.7GB)
- [ ] Benchmark: `./llama-cli -m model.gguf -p "Hello" -n 128 -t $(nproc) --bench`
- [ ] Record: tokens/s, RAM usage, CPU %, thermals
- [ ] NUMA test: `numactl --cpunodebind=0 --membind=0 ./llama-cli ...`
- [ ] Multi-instance: run N workers, measure aggregate throughput

## Phase 5: GPU Inference (Phase 2 — When GPUs Arrive)
- [ ] GPU install: seat, power cables, PCIe width verified
- [ ] Driver: `nvidia-smi` shows all GPUs, correct VRAM
- [ ] llama.cpp GPU offload: `-ngl 99` test
- [ ] vLLM test (if VRAM permits): serve 7B/13B
- [ ] Multi-GPU: tensor parallel, pipeline parallel
- [ ] Power draw at wall: `ipmitool sensor` / PDU reading

## Phase 6: Production Role Assignment
- [ ] Assign role: inference head / DB / scraper / training / orchestration
- [ ] Deploy agent fleet config
- [ ] Register with Lyra watchdog (systemd service)
- [ ] Add to monitoring dashboards
- [ ] Document in Hardware Fleet workspace (AnythingLLM #9)

## Sign-Off
- [ ] All phases complete
- [ ] Benchmarks recorded in bring-up doc
- [ ] Role assigned and communicated to DealsDesk
- [ ] Moved from "inbound" to "deployed" in opportunity_mine
```

## Implementation: Creating Both Docs via AnythingLLM API

```python
import requests, json

API_KEY="491D...VG"  # altair-upload
BASE = "http://localhost:3001/api"

headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

def create_doc(workspace_id, title, content, metadata):
    resp = requests.post(
        f"{BASE}/documents",
        headers=headers,
        json={
            "workspaceId": workspace_id,
            "title": title,
            "text": content,
            "metadata": metadata
        }
    )
    return resp.json()

# Workspace 9 = Hardware Fleet
WS = 9

# Doc 1: Inbound Log
inbound_meta = {
    "type": "hardware-inbound",
    "status": "inbound",
    "tags": ["hardware-inbound", "inbound", "dl380p-g8"],
    "model": "DL380p Gen8",
    "quantity": 2
}

# Doc 2: Bring-Up Checklist
checklist_meta = {
    "type": "bringup-checklist",
    "status": "not-started",
    "tags": ["bringup-checklist", "checklist", "pinned", "dl380p-g8"],
    "pinned": True
}
```

## SQL Verification (AnythingLLM SQLite)

```sql
-- Verify both docs created in Workspace 9
SELECT id, filename, json_extract(metadata, '$.type') as type,
       json_extract(metadata, '$.tags') as tags,
       json_extract(metadata, '$.pinned') as pinned
FROM workspace_documents
WHERE workspaceId = 9
  AND json_extract(metadata, '$.type') IN ('hardware-inbound', 'bringup-checklist')
ORDER BY createdAt DESC;
```

## Integration Points

| System | Integration |
|--------|-------------|
| **DealsDesk** | Link `opportunity_mine` record to inbound doc via `metadata.dealsdesk_id` |
| **Lyra** | Bring-up checklist phases 1-3 feed Lyra's fleet health telemetry |
| **Meghan** | Phase 6 sign-off triggers "Always Tell Meghan" notification |
| **Altair** | Hardware capacity updates → infrastructure planning research rounds |

## Why Two Docs?

1. **Inbound Log** = permanent record of what was bought, from whom, at what price, with what specs. Never delete. Reference for warranty, resale, inventory audit.
2. **Bring-Up Checklist** = working document. Gets checked off, updated, unpinned when complete. The *process* artifact.

Separation means the checklist can be messy/transient while the inbound log stays clean/canonical.

## Version History

| Date | Change |
|------|--------|
| 2026-07-19 | Created from DL380p G8 documentation pattern (docs 195, 196 in AnythingLLM) |