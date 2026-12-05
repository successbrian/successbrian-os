# DL380p Gen8 Bring-Up Checklist

**Created:** Jul 19, 2026  
**Source Session:** DL380p G8 inbound hardware (2 units, 128GB DDR3 each, 2× E5-2680 v2 per server)

---

## Hardware Specifications (Confirmed from eBay Listing)

| Component | Spec |
|-----------|------|
| **Model** | HPE ProLiant DL380p Gen8 |
| **Quantity** | 2 units |
| **CPU** | 2× Intel Xeon E5-2680 v2 per server (20C/40T, 2.8/3.6 GHz, 25MB L3) |
| **RAM** | 128GB DDR3-1600 ECC per server (256GB total across 2) |
| **RAID** | P420i controller (FBWC optional) |
| **Storage Bays** | 8× 2.5" SFF (SAS/SATA) |
| **Network** | 4× 1GbE (Embedded NC375i) |
| **PCIe** | 3× PCIe 3.0 slots (2× x8, 1× x16) |
| **Power** | 2× 750W Redundant PSU |
| **Form Factor** | 2U Rackmount |
| **Platform** | X79/C602 (LGA 2011, DDR3) |
| **iLO** | iLO 4 (dedicated NIC) |

---

## CPU Inventory Compatibility

| Spare CPUs Available | Compatible with DL380p G8? |
|---------------------|---------------------------|
| E5-2650 v2 (8C/16T) | ✅ Yes — LGA 2011, DDR3 |
| E5-2680 v2 (10C/20T) | ✅ Yes — LGA 2011, DDR3 |
| E5-2697 v2 (12C/24T) | ✅ Yes — LGA 2011, DDR3 |
| E5-2697 v3 (14C/28T) | ❌ No — LGA 2011-3, DDR4 (X99) |
| E5-2697 v4 (18C/36T) | ❌ No — LGA 2011-3, DDR4 (X99) |

**Note:** 4× X79 motherboards on order — compatible with all v1/v2 CPUs. DL380p G8 is the production-grade version of X79 platform.

---

## Phase 1: Immediate Use (Inference Brain)

**Target:** Offload 780M inference from K11-Alpha

**Plan:**
1. Rack both DL380p G8 units
2. Install Ubuntu Server 24.04 LTS
3. Configure iLO 4 with static IPs, remote console
4. Validate RAID: Create RAID 1 for OS (2× NVMe via adapter or SATA SSD), RAID 5/6 for data (remaining bays)
5. Install llama.cpp + vLLM stack
6. Benchmark: Qwen 2.5 7B single-node throughput
7. Configure A2A hub registration as `k11-inference-1` and `k11-inference-2`
8. Route 50% inference traffic from K11-Alpha

**Expected Capacity:**
- 2× 20C/40T = 40C/80T total
- 256GB DDR3 = ~200GB usable for model weights
- Can run 4-8 concurrent Qwen 2.5 7B workers (32GB each)
- PCIe 3.0 x16 slots available for future GPU addition

---

## Phase 2: Scrapers + Database (After Inference Stable)

**Target:** Move PostgreSQL + scraper fleet off K11-Alpha

**Plan:**
1. PostgreSQL Primary on DL380p G8 #1 (128GB RAM, NVMe)
2. PostgreSQL Replica on DL380p G8 #2 (128GB RAM, NVMe)
3. Scraper workers: 8-16 SFF nodes via Proxmox LXC on both
4. Redis + Qdrant on same nodes
5. SearXNG instance on dedicated LXC
6. Migrate AnythingLLM SQLite → PostgreSQL on DL380p

**Capacity:**
- 256GB total RAM supports 4-8GB per LXC × 32-64 containers
- P420i RAID + NVMe adapters = sufficient IOPS for DB
- 8× 2.5" bays per server = 4× OS + 4× data per server

---

## NUMA Topology Awareness (Critical)

**E5-2680 v2 = 2 NUMA nodes per socket (10 cores each)**
```
Socket 0: NUMA 0 (cores 0-9) + NUMA 1 (cores 10-19)
Socket 1: NUMA 2 (cores 20-29) + NUMA 3 (cores 30-39)
```

**Optimization Rules:**
- Pin llama.cpp workers to single NUMA node: `numactl --cpunodebind=0 --membind=0`
- Allocate model weights to local NUMA memory
- PostgreSQL: 1 instance per NUMA node (4 total) or 1 per socket (2 total)
- Run `numactl --hardware` to verify topology after boot

---

## Bring-Up Checklist

### Pre-Rack
- [ ] Verify both units received, no shipping damage
- [ ] Inventory CPUs: confirm 2× E5-2680 v2 per server
- [ ] Inventory RAM: confirm 128GB DDR3 per server (8× 16GB or 4× 32GB)
- [ ] Check iLO 4 firmware version
- [ ] Prepare static IPs for iLO (2), OS (2), A2A (2)

### Physical Install
- [ ] Rack both units (2U each)
- [ ] Connect redundant power (PDU A + PDU B)
- [ ] Connect management network to iLO ports
- [ ] Connect data network to NIC ports
- [ ] Label cables and ports

### Firmware & BIOS
- [ ] Update iLO 4 to latest firmware
- [ ] Update System ROM (BIOS) to latest
- [ ] Update P420i firmware
- [ ] Update NIC firmware
- [ ] Configure BIOS: NUMA = Enabled, Power = Max Performance, PCIe = Gen3

### RAID & Storage
- [ ] Insert OS drives (2× 480GB SATA SSD per server, RAID 1)
- [ ] Insert data drives (4× 1.92TB NVMe via U.2 adapter or SAS SSD, RAID 5/6)
- [ ] Configure P420i: Enable FBWC if battery present
- [ ] Verify logical drives visible in BIOS

### OS Install (Ubuntu 24.04 LTS)
- [ ] Boot from USB, install Ubuntu Server
- [ ] Partition: 100GB OS (RAID 1), rest for data (RAID 5/6)
- [ ] Install OpenSSH server
- [ ] Configure static IPs
- [ ] Harden: disable password auth, SSH keys only, fail2ban, ufw

### Validation
- [ ] `lscpu` — verify 40C/80T, NUMA topology
- [ ] `free -h` — verify 128GB RAM
- [ ] `lsblk` — verify RAID arrays
- [ ] `ipmitool sensor` — verify thermals, fans, power
- [ ] `nvidia-smi` — if GPU added later

### LLM Stack
- [ ] Install llama.cpp (AVX2 build for E5-2680 v2)
- [ ] Install vLLM (check AVX2 compatibility)
- [ ] Pull Qwen 2.5 7B GGUF (Q4_K_M)
- [ ] Benchmark: `llama-bench -m model.gguf -t 40 -ngl 0`
- [ ] Configure A2A hub registration
- [ ] Test inference endpoint

### Monitoring
- [ ] Install node_exporter
- [ ] Configure Prometheus scrape
- [ ] Add to Lyra fleet_health (ipmitool + smartctl + df)
- [ ] Alert thresholds: CPU >85°C, RAM >90%, Disk >85%

### Documentation
- [ ] Create Inbound Log in AnythingLLM Hardware Fleet (workspace 9)
- [ ] Create Bring-Up Checklist in AnythingLLM Hardware Fleet
- [ ] Update infra_requirements.py with acquired nodes
- [ ] Record purchase price in hardware_price_history

---

## Pricing Reference

| Item | Source | Price |
|------|--------|-------|
| DL380p Gen8 2× E5-2680 v2, 128GB, P420i, 8× SFF | eBay | $350-450/unit |
| 2 units | | $700-900 total |

**Cost per core:** $700 / 80 cores = $8.75/core  
**Cost per GB RAM:** $700 / 256GB = $2.73/GB  

**Comparison:** R740XD (DDR4) at $899 = 44C/88T, 256GB = $20.43/core, $3.51/GB  
DL380p G8 is 2.3× better $/core, comparable $/GB — excellent for DDR3 workloads.

---

## Integration with Infra Requirements

```python
# Update in infra_requirements.py after bring-up:
Spec(
    name="dl380p_gen8_inference",
    workload="DDR3 Inference Head (Phase 1)",
    nodes_needed=2,
    nodes_acquired=2,  # After racking
    budget_per_node=400,
    search_queries=[],
    required={"min_cpu_cores": 40, "min_ram_gb": 128, "platform": "dl380p_gen8"},
    acquired=[{"desc": "DL380p Gen8 2x E5-2680 v2 128GB", "price": 375}]
)
```

---

## Related Files

- AnythingLLM Hardware Fleet (workspace 9): `HARDWARE_INBOUND_DL380p_G8_2026-07-19-84d85020.md`
- AnythingLLM Hardware Fleet (workspace 9): `DL380p_G8_BRINGUP_CHECKLIST_9312cc40.md`
- `infra_requirements.py` — spec registry entry after acquisition
- `references/ddr3-platform-value.md` — Why DDR3 still has value in 2026