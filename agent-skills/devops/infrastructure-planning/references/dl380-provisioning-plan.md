# DL380 Provisioning Plan — Weekend Hardware Sprint (Jul 24-26, 2026)

## Context: Hardware Reality Checks (Jul 24)

**User Corrections During Session:**
1. "we do not OWN gamma. we rent it." — Gamma is rented (Hetzner/equivalent), not owned
2. "two of our DL 380's are sitting at my door" — 2x DL380 arriving TODAY (Jul 24)
3. "K-11 Bravo exists" — Second K11 node confirmed, specs unknown
4. "DL380 GPU config: TBD by Brian" — Must ask Brian for GPU spec and OS choice

## Current Hardware State (Verified)

| Asset | Ownership | Status | GPU | OS | Notes |
|-------|-----------|--------|-----|-----|-------|
| K11-Alpha | OWNED | ACTIVE | 4x RTX 3060 12GB | Ubuntu 22.04 | Primary inference head |
| K11-Bravo | OWNED | PROVISIONING | TBD | TBD | Exists, needs inventory |
| DL380-1 | OWNED | ARRIVING TODAY | TBD by Brian | TBD by Brian | GPU compute #1 |
| DL380-2 | OWNED | ARRIVING TODAY | TBD by Brian | TBD by Brian | GPU compute #2 |
| Gamma | RENTED | RUNNING | UNVERIFIED | Unknown | Run `ssh gamma_reverse "nvidia-smi"` |
| VPS-LiteLLM | RENTED | PLANNED | None | Ubuntu | Hostinger KVM-4 |

## DL380 Provisioning Checklist

### Phase 0: Pre-Arrival (Now)
- [ ] Confirm exact DL380 model (Gen8? Gen9? Gen10?)
- [ ] Ask Brian: **GPU config** — What GPUs? How many per node? (RTX 3060? A2000? A4000? 3090?)
- [ ] Ask Brian: **OS choice** — Ubuntu 22.04 LTS vs Proxmox VE 8.x
- [ ] Prepare rack space, power (240V preferred), network cables
- [ ] Verify iDRAC/iLO access credentials

### Phase 1: Physical Install (Jul 24-25)
- [ ] Rack both DL380s
- [ ] Connect power (PDU, 240V if available)
- [ ] Connect network (1GbE management, 10GbE data if cards present)
- [ ] Verify iDRAC/iLO accessible from Alpha
- [ ] Inventory actual hardware: CPU, RAM, storage, PCIe slots, GPU power cables

### Phase 2: OS Install (Jul 25)
**If Ubuntu 22.04:**
- [ ] PXE boot or USB install Ubuntu 22.04 Server
- [ ] Install NVIDIA drivers (535+), CUDA 12.x, nvidia-container-toolkit
- [ ] Configure SSH keys from Alpha
- [ ] Join Tailscale mesh
- [ ] Set up reverse SSH tunnel to Alpha (like gamma_reverse)

**If Proxmox VE:**
- [ ] Install Proxmox VE 8.x
- [ ] Create LXC for each GPU workload (GPU passthrough via `vfio-pci`)
- [ ] Configure PCIe passthrough for GPUs
- [ ] Set up SSH + Tailscale on host
- [ ] Create VM for orchestration services

### Phase 3: Integration (Jul 25-26)
- [ ] Deploy Hermes gateway profiles (inference workers)
- [ ] Register on A2A hub (altair, meghan, lyra, dealsdesk can route)
- [ ] Configure Kilo Gateway / Ollama for local models
- [ ] Add to Lyra watchdog SERVICES list
- [ ] Add to cron collision analyzer
- [ ] Update INVENTORY.md with actual specs

### Phase 4: Workload Assignment (Jul 26+)
- [ ] Qwen daemon → DL380 (local inference, no 429)
- [ ] Deep research loop workers → DL380
- [ ] SearXNG processor workers → DL380
- [ ] Training pipeline (future Gemma 4) → DL380
- [ ] K11-Alpha → dedicated 780M inference (RTX 3060 x4)

## Decision Matrix: Ubuntu vs Proxmox

| Factor | Ubuntu 22.04 | Proxmox VE 8.x |
|--------|--------------|----------------|
| **GPU Passthrough** | Native (bare metal) | Via LXC/VM + vfio-pci |
| **Multi-tenancy** | Docker/compose | Native LXC + VM |
| **Management** | SSH + Ansible | Web UI + API + SSH |
| **Learning Value** | Standard Linux | Proxmox/LXC/replication practice |
| **Brian's Preference** | TBD | TBD |
| **Current Fleet** | Alpha = Ubuntu | None yet |
| **DDR3 Hardware Fit** | ✅ Native | ✅ Good for LXC practice |

**Recommendation:** Ask Brian. Both valid. Proxmox gives "flight simulator" for skills transferring to DDR5/EPYC fleet.

## K-11 Bravo Provisioning (Parallel)

Same checklist as DL380 but:
- Already in rack (presumably)
- CPU: 2x E5-2650 v2 (confirmed by user)
- RAM: 192GB DDR3 (presumed same as Alpha)
- Role: Secondary compute / DB / orchestration
- GPU: TBD (may not need GPU if DL380s handle inference)

## Gamma GPU Verification (Blocking D-003)

**Command:** `ssh gamma_reverse "nvidia-smi"`

**Expected Outcomes:**
- **GPU Present:** Returns GPU list (model, VRAM, driver version) → D-003 executes (SSH forward for LLM inference)
- **No GPU:** Returns "command not found" or "no devices" → D-003 deferred, Gamma = CPU-only scraper node
- **SSH Fails:** Tunnel down → Fix reverse tunnel first

**If GPU Verified:** Route Nemotron Ultra / kilo-auto/free inference via Gamma to offload Alpha.

## Inventory Updates Required

After provisioning, update `/home/successbrian/INVENTORY.md`:

```bash
python3 inventory.py touch hardware
# Edit HARDWARE section with actual DL380 specs
python3 inventory.py touch profiles  
# Add new Hermes profiles for DL380 workers
python3 inventory.py decision G-004 GO  # DL380 GPU config decided
python3 inventory.py decision G-005 GO  # DL380 OS decided
python3 inventory.py decision G-006 GO  # K-11 Bravo specs known
```

## Related Skills
- `hardware-deployment-patterns` — Rack server sourcing, power planning
- `ecosystem-orchestration` — Profile consolidation, systemd deployment, inventory system
- `kilocode-model-selector` — Model routing to new GPU nodes