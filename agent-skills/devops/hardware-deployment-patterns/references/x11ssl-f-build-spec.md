# X11SSL-F Build Specification (Node Echo)

> Status: Core compute platform locked. Chassis and PSU part numbers confirmed by Gemini.
> Last updated: July 26, 2026
> Source: Gemini conversation, Supermicro manual (MNL-1785), verified web sources.

## Core Specification

| Component | Selected Hardware | Notes |
|-----------|-------------------|-------|
| Motherboard | Supermicro X11SSL-F | Micro-ATX (9.6" x 9.6"), LGA 1151, Intel C232 chipset, IPMI 2.0, 6x PWM fan headers |
| CPU | Intel Xeon E3-1230 v6 (SR328) | 4C/8T, 3.50GHz Base / 3.90GHz Turbo, 72W TDP, no integrated GPU |
| RAM | 64GB (4x16GB DDR4 ECC UDIMM) — LOCKED | 32GB UDIMMs blocked by CPU IMC (8Gb die density limit). UDIMM only — RDIMM will not POST |
| GPU | RTX 3060 12GB | PCIe 3.0 x16, 170W TDP, native compatibility with X11SSL-F slot |
| Penny CPU Instance | 4 vCPUs, 14 GB RAM | 24/7 anchor workload, last to shut down |
| Penny GPU Instance | RTX 3060 12GB dedicated VRAM | GPU-accelerated inference, separate from CPU instance |
| PSU | PWS-665-PQ (665W 80+ Bronze, fixed harness) for SC842 | Or PWS-406P-1R (400W 80+ Gold hot-swap) / PWS-505P-1R (500W 80+ Platinum) for SC823 |
| PSU PDB | PDB-PT823-2824 or PDB-PT523-2824 | Outputs standard 24-pin ATX + 8-pin EPS CPU power |
| Storage | Proxmox boot: 1x128GB NVMe SSD (inventory) | OS, Proxmox hypervisor, LXC containers, Penny VM disk. **Secondary only:** 4x 2.5" laptop HDDs (250GB + 320GB each, wiped & formatted) = ~1.1 TB — for backup targets, scrape data archive, ISO/template repo. Do NOT use laptop HDDs for primary storage. Onboard Intel C232 SATA (6x ports), no HBA needed |
| Case | Supermicro SC842TQ-665B (4U) — RECOMMENDED | Quiet (~35-45 dBA), full-height PCIe, standard active tower cooling, TQ direct-wire backplane |
| Case (Alt) | Supermicro SC823TQ-653B (2U) | Compact but loud (~55-65 dBA), low-profile PCIe only (needs risers) |
| Purpose | Shared ecosystem infrastructure layer — everything used by more than one domain/agent lives here | Node Echo — decommissioning Node Zero (VPS), migrating all shared services here |
| IPMI | AST2400 BMC (on -F version only) | HTML5 KVM over LAN, default creds ADMIN/ADMIN |
| PCIe | 3.0 x8/x8/x4 | |
| BIOS | VT-d enabled, C-States disabled, EIST disabled | CPU passthrough to Proxmox |
| Proxmox | CPU passthrough (Type=host), no ballooning for Penny | 4 vCPUs pinned to Penny VM |
| Coral TPU USB | Google Coral TPU (USB) | Frigate camera person detection (front door, garage). Plugged into Node Echo USB port. |
| Frigate | Docker container on Node Echo | NVR + camera detection pipeline, Coral TPU accelerated |

## Key Compatibility Rules

- **Memory Strictness**: Intel C232 chipset + Xeon E3-1200 v6 strictly require Unbuffered ECC (UDIMM) modules. Registered ECC (RDIMM) or Load-Reduced (LRDIMM) will fail to POST.
- **32GB UDIMMs Blocked**: CPU IMC only supports up to 8Gb die density. 32GB UDIMMs use 16Gb chips — POST failure or crash. No BIOS workaround.
- **Front Panel Pinouts**: X11SSL-F natively accepts the proprietary 16-pin Supermicro front panel ribbon cable. No jumper breakout adapters needed.
- **Thermal Design**: 72W TDP is very easy to cool. No heavy heatsink or high-current power distribution needed.
- **Penny VM RAM**: 14 GB dedicated (not 12 GB). 4 vCPUs pinned, no ballooning. Proxmox Type=host for CPU passthrough.
- **Laptop HDDs are secondary only**: 5400 RPM 2.5" laptop drives (Toshiba MK2555GSXF, HGST/WD, Toshiba MQ01ABF032, Seagate Momentus Thin ST320LT012) lack the IOPS for Proxmox primary storage. Use them for backup, scrape archive, ISOs only.
- **Coral TPU USB**: Local USB device — must be on the same machine as Frigate. Cannot be accessed remotely by Frigate on another host.

## NOT on This Machine

- Entire DealsDesk agent (all sub-agents, code, non-shared resources) → Precision 3620 tower
- AnythingLLM → Precision 3620 tower

## Shared Infrastructure Services

### LXC Containers (unprivileged)
| Service | RAM | Purpose |
|---------|-----|---------|
| n8n | <512 MB | Workflow automation |
| SearXNG | ~300 MB | Search aggregator |
| PostgreSQL+pgvector | 2-4 GB | Database backbone, vector storage |
| Nginx/Tailscale | <256 MB | Reverse proxy, VPN gateway |
| Proxmox hypervisor | ~1.5 GB | VM/LXC management |

### Host Services (not in LXC)
| Service | Purpose |
|---------|---------|
| Redis | Caching/message queue |
| A2A Hub | Agent communication backbone |
| LiteLLM | LLM routing/proxy |
| Project manager + workflow scripts | QA, task creation, assignment, blocker investigation |
| Financial aggregator | Ecosystem financial summary |
| Frigate (Docker) + Coral TPU | Camera person detection (front door, garage) |

### Agents (running on Node Echo, host processes)
| Agent | Type | Purpose |
|-------|------|---------|
| Mavity | Hermes agent | Agent fleet scouting, pattern discovery |
| Lyra | Custom watchdog | Service health monitoring, auto-restart |

### Resource Budget (64 GB — locked)
| Resource | Total | Penny-CPU | Penny-GPU | Remaining (shared pool) |
|----------|-------|-----------|-----------|--------------------------|
| CPU threads | 8 | 4 vCPUs | 1 vCPU | 3 threads (shared by all LXC + host services) |
| RAM | 64 GB | 14 GB | 4 GB | ~45 GB (shared by all LXC + host services) |
| VRAM | — | — | 12 GB (RTX 3060) | — |
| Storage | NVMe SSD (boot) + 4x HDDs (secondary) | ~30 GB | ~30 GB | ~1.1 TB HDDs (secondary only: backup, scrape archive, ISOs). Primary: NVMe SSD |

## Component Harvesting Strategy

When pulling parts from an existing Supermicro chassis:

| Component | Priority | Notes |
|-----------|----------|-------|
| PSU & PDB | High | Retain 400W 80+ Gold. Ensure PDB has 24-pin ATX + 8-pin EPS CPU power |
| Fans | High | Supermicro hot-swappable PWM fan modules (Nidec/Delta). Connect to X11SSL-F's 4-pin fan headers. IPMI manages fan curves |
| Drive Trays & Backplane | Medium | Retain 3.5" hot-swap caddies and SAS/SATA backplane. Single 1TB HDD runs via internal SATA cable |
| Existing Components | Discard | Pull desired parts, discard the rest |

## Storage Allocation Pattern

**Primary storage (NVMe SSD):** Proxmox boot, LXC containers, Penny VM disk. Fast random IOPS required for database and model loading.

**Secondary storage (laptop HDDs):** Backup targets, scrape data archive, ISO/template repo. 5400 RPM laptop drives are acceptable for sequential/write-heavy cold storage but will cripple random I/O workloads.

**Laptop HDD models in inventory:**
| Position | Model | Capacity | Speed | Notes |
|----------|-------|----------|-------|-------|
| Top Left | Toshiba MK2555GSXF | 250 GB | 5400 RPM | SATA II, Apple OEM (655-1530B) |
| Top Right | HGST / Western Digital | ~250-320 GB | 5400 RPM | SATA 3Gb/s or 6Gb/s |
| Bottom Left | Toshiba MQ01ABF032 | 320 GB | 5400 RPM | 7mm thin laptop |
| Bottom Right | Seagate Momentus Thin (ST320LT012) | 320 GB | 5400 RPM | 7mm thin, HP OEM (647682-001) |

**Mounting:** 2.5" laptop drives require a 2.5-to-3.5" adapter bracket (e.g., Supermicro MCP-220-00043-0N or Icy Dock converter) to fit in standard 3.5" drive caddies. Direct mounting in 3.5" trays without adapters will not align with backplane connectors.

## Chassis Selection: SC842TQ-665B (4U) — Recommended

| Factor | SC842TQ-665B (4U) | SC823TQ-653B (2U) |
|--------|---------------------|---------------------|
| Acoustics | Quiet (~35-45 dBA) via 80mm/92mm fans | Loud (~55-65 dBA) via 80mm x 38mm high-RPM fans |
| PCIe Expansion | Full-height, full-length (no risers) | Low-profile half-height only (requires risers) |
| CPU Cooling | Standard active tower or 4U quiet heatsinks | Low-profile passive or high-RPM active 2U coolers |
| Backplane | TQ series (direct 7-pin SATA/SAS wiring) | TQ series (direct 7-pin SATA/SAS wiring) |
| PSU | PWS-665-PQ (665W, fixed harness) | PWS-406P-1R (400W hot-swap) or PWS-505P-1R (500W) |
| PDB | PDB-PT823-2824 or PDB-PT523-2824 | PDB-PT823-2824 or PDB-PT523-2824 |

## Cooling & IPMI Fan Curves

### Fan Zone Wiring
| Zone | Fans | Purpose |
|------|------|---------|
| FAN1 & FAN2 | Rear exhaust / CPU active heatsink | CPU cooling |

### IPMI Fan Configuration
- IPMI web interface > Configuration > Fan Mode > **Optimal** (or Standard)
- Avoid Full Speed or Heavy I/O modes — forces 100% duty cycle, extreme noise
- Optimal mode idles fans at ~1,200-1,600 RPM, spins up dynamically when CPU crosses 65°C