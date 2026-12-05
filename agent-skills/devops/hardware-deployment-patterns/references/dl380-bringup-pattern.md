# DL380 Bring-Up Pattern — Owned GPU Compute Nodes (UPDATED Aug 12, 2026)

## Context
Two HP ProLiant DL380p Gen8 servers are in Brian's possession (confirmed Aug 12, 2026). These are the **ONLY rack-mount equipment** in the fleet. No DL360s exist (Gen 9 or Gen 10).

## Hardware Reality (Brian Confirmed Aug 12)

| Spec | DL380 #1 | DL380 #2 |
|------|----------|----------|
| **Model** | HP ProLiant DL380p Gen8, 2U rackmount | HP ProLiant DL380p Gen8, 2U rackmount |
| **CPUs** | 2x E5-2670 V2 — 2.5GHz, 25MB SmartCache, 10C/20T each (20C/40T total) | 2x E5-2670 V2 — 2.5GHz, 25MB SmartCache, 10C/20T each (20C/40T total) |
| **RAM** | 128GB DDR3 ECC (16x 8GB 10600R Registered) | 128GB DDR3 ECC (16x 8GB 10600R Registered) |
| **GPUs** | **2 GPUs (models UNKNOWN)** | **2 GPUs (models UNKNOWN)** |
| **RAID** | P420 with 1GB cache + battery | P420 with 1GB cache + battery |
| **Drives** | 2x 1TB 7.2K 6G 2.5" SATA, 6x blanks | 2x 1TB 7.2K 6G 2.5" SATA, 6x blanks |
| **PSU** | 2x 750W | 2x 750W |
| **Missing** | No bezel, rails, or power cords (server pull, minor abrasions) | No bezel, rails, or power cords (server pull, minor abrasions) |

**⚠️ CRITICAL GAP (Aug 12):** GPU models are UNKNOWN. Need to identify exact models to size inference capacity. 4 GPUs total across 2 nodes changes the inference fleet math entirely.

**⚠️ STATUS CORRECTION:** Previous inventory listed these as "Pending install" bare-bones. They are NOT bare-bones — they have dual GPUs + 128GB RAM each. They are physically in possession, not "arriving."

## Bring-Up Checklist (Adjusted for Current State)

### Phase 0: Interrogate (Immediate — GPU Identification)
```bash
# On each DL380 via iDRAC/iLO or local console:
lspci | grep -i vga        # GPU models
lspci -nn | grep -i nvidia # NVIDIA specific
nvidia-smi                 # If drivers installed
dmidecode -t processor     # CPU details
dmidecode -t memory        # RAM details, confirm 128GB
hpasmcli -s "show powersupply"  # PSU health
hpacucli ctrl all show config   # RAID config
```

**Critical Specs to Capture NOW:**
- Exact GPU models (RTX 3060? A2000? A4000? 3090? T4? Other?)
- GPU VRAM per card
- GPU power connectors present (6-pin, 8-pin, 12VHPWR?)
- iLO version and network config
- Whether OS is already installed or bare metal

### Phase 1: Power & Rack
- [ ] Rack mount (2U each) — need rails
- [ ] PDU connection — **240V preferred** (efficiency, headroom)
- [ ] Power cords sourced (standard C13/C14)
- [ ] Network: 1GbE mgmt (iLO), 10GbE data if cards present
- [ ] Label: `DL380-1`, `DL380-2` front and back

### Phase 2: OS Decision (Ask Brian — But GPU Already Present)
**Decision Point (Ask Brian):**
| Option | Pros | Cons |
|--------|------|------|
| **Ubuntu 22.04 LTS** | Matches Alpha, native GPU, simple, Ansible-ready | No multi-tenancy |
| **Proxmox VE 8.x** | LXC for scrapers/DB, VM for GPU passthrough, learning transfers to DDR5 fleet | GPU passthrough complexity (vfio-pci, IOMMU) |

**If Ubuntu:**
- PXE or USB install
- `ubuntu-drivers autoinstall` → NVIDIA 535+
- `nvidia-container-toolkit` for Docker/Ollama
- Tailscale, SSH keys from Alpha

**If Proxmox:**
- Install Proxmox VE 8.x (ISO)
- Enable IOMMU: `intel_iommu=on` (Xeon)
- `vfio-pci` bind for GPU PCIe IDs
- Create LXC for each non-GPU workload
- Create VM with GPU passthrough for inference
- **Learning value:** Proxmox/LXC/replication = "flight simulator" for EPYC 9004 fleet

### Phase 3: Fleet Integration
- [ ] Hostname: `dl380-1`, `dl380-2`
- [ ] Tailscale join (auth key from Alpha)
- [ ] Reverse SSH tunnel to Alpha: `ssh -R 2222:localhost:22 successbrian@alpha`
- [ ] A2A hub registration: `curl -X POST http://100.118.196.66:18087/... agents/register`
- [ ] Hermes gateway profile (inference worker)
- [ ] Lyra watchdog: add to `SERVICES` list
- [ ] Cron collision analyzer: add to targets
- [ ] INVENTORY.md / fleet-inventory-aug2026.md update with GPU models

### Phase 4: Workload Assignment (Depends on GPU Models)
| Workload | Target | Reason |
|----------|--------|--------|
| **If GPUs = RTX 3060 12GB (48GB VRAM total)** | Penny instances, Qwen 7B/14B, batch inference | 4×12GB = 48GB VRAM |
| **If GPUs = RTX A4000 16GB (64GB VRAM total)** | 70B models at Q4, concurrent Penny + training | 4×16GB = 64GB VRAM |
| **If GPUs = RTX 3090/4090 24GB (96GB VRAM total)** | 70B models at Q8, training, heavy inference | 4×24GB = 96GB VRAM |
| **If GPUs = T4 16GB (64GB VRAM total)** | High-throughput batch inference, no display | Turing arch, efficient |
| **CPU-only fallback (if GPUs unusable)** | Ollama CPU inference, 70B models in 128GB RAM | 256GB total RAM across 2 nodes |

**People_unified (242GB) destination:** DL380 #1 per plan
**Ollama inference offload:** DL380 #2 per plan

### Phase 5: Power Planning (DDR3 Xeon + GPU)

| Component | Est. Power (per node) |
|-----------|------------------------|
| 2× E5-2670 V2 (10C, 115W) | 230W |
| 128GB DDR3 (16×8GB) | ~60W |
| **2× GPU (varies by model)** | **See below** |
| RAID, fans, overhead | 150W |

**GPU Power Scenarios:**
| GPU Model | Power per GPU | Total GPU Power | Node Total | PSU Headroom (2×750W=1500W) |
|-----------|---------------|-----------------|------------|-----------------------------|
| RTX 3060 12GB | 170W | 340W | ~780W | 720W headroom ✅ |
| RTX A4000 16GB | 140W | 280W | ~720W | 780W headroom ✅ |
| RTX A2000 12GB | 70W | 140W | ~580W | 920W headroom ✅ |
| RTX 3090 24GB | 350W | 700W | ~1140W | 360W headroom ⚠️ tight |
| RTX 4090 24GB | 450W | 900W | ~1340W | 160W headroom ❌ risky |
| T4 16GB | 70W | 140W | ~580W | 920W headroom ✅ |

**Need:** 240V circuit = 12A @ 240V = 2,880W headroom (plenty for 2 nodes @ any config).

## Inventory Tracking

Update `hardware-deployment-patterns/references/fleet-inventory-aug2026.md` after GPU identification:
```bash
# Update the DL380 specs with actual GPU models
# Update status from PENDING_INSTALL to appropriate state
```

Update `/home/successbrian/INVENTORY.md` after bring-up:
```bash
python3 inventory.py touch hardware
# Edit HARDWARE section with actual specs including GPU models
python3 inventory.py decision G-004 GO  # DL380 GPU config CONFIRMED
python3 inventory.py decision G-005 GO  # DL380 OS
```

## Related
- `infrastructure-planning` — `references/dl380-provisioning-plan.md` (full weekend sprint plan)
- `ecosystem-orchestration` — `references/inventory-system.md` (master inventory)
- `kilocode-model-selector` — Model routing to new GPU nodes
- `hardware-deployment-patterns` — `references/fleet-inventory-aug2026.md` (current fleet state)