---
name: hardware-deployment-patterns
description: "Patterns and lessons for deploying the full ecosystem hardware fleet — Xeon servers, mini PCs, rack servers, GPU nodes, Android emulation, Postgres migration, and fleet inventory. Covers everything from LGA 2011/DDR3 to DDR5 mini PCs to DL380 Gen8 rack servers."
version: 1.2.0
author: Altair / SuccessBrianOS
tags: [hardware, servers, rack, power, dealsdesk]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Deployment Patterns

## Pattern: Rack Server Discovery (Preferred)

**When:** Deploying 4+ Xeon systems for ecosystem needs

**Process:**
1. **Let DealsDesk source** — He has the eBay pipeline and pricing expertise
2. **Focus on rack form factor** — 1U/2U rackmount servers are more efficient
3. **Power planning** — 120V requires 2x 20A circuits per rack; 240V is more efficient

## Pattern: LGA 2011 (X79) DDR3 ECC Multi-GPU Workstation Build

**Real Pricing (Jul 2026, confirmed by Brian):**

| Component | Real Cost | Notes |
|-----------|:---:|-------|
| X79 board (SJS/SEJISHI) | ~$96 all-in | Imported, includes fees |
| 2× E5-2650 v2 | ~$4 | $30 total for 16 CPUs ($1.88/ea) |
| 64GB DDR3 ECC (4×16GB) | ~$40 | Server surplus |
| 2× Tesla M40 24GB | ~$150 | eBay |
| 1GbE x1 NIC | ~$12 | For private inference network |
| **Per board total** | **~$302** | |
| **Full 4-board fleet** | **~$1,208** | 8 CPUs, 256GB RAM, 192GB VRAM |

**⚠️ URGENT — LGA 2011 DDR3 ECC RDIMM Sourcing:**
16x 16GB DDR3 ECC RDIMM needed immediately for 4 boards at 64GB each. eBay is the primary source at $20-35 each. Total ~$800-1,400 used. Do NOT delay — DDR3 ECC server RAM is increasingly scarce.

**⚠️ Pitfall — DDR3 ECC vs Non-ECC:**
LGA 2011 X79 boards REQUIRE DDR3 ECC. Non-ECC DDR3 will not POST on most X79 boards. Always verify ECC support in the motherboard QVL before purchasing.

**⚠️ Pitfall — Registered vs Unbuffered decides 32GB (E5 vs E3/i7):**
The CPU family, not the chipset, decides whether 32GB sticks work:
- **Xeon E5-2650 v2** (the X79 fleet's CPU — 16 in inventory on Supermicro X9DR3-F) supports **registered DDR3 (RDIMM/LRDIMM)** → **32GB DDR3 ECC RDIMM works** and is the correct RAM path (already the plan in `inv_inventory`: "32GB DDR3 ECC REG (RDIMM) for X79 build"). Cheap 32GB DDR3 RDIMMs are quad-rank (4Rx4) — fine at 1-2 DIMMs/channel, but can't max all 8 slots/CPU at full speed.
- **Consumer Core i7** (3820/3930K/3960X/4820K/4930K/4960X) on LGA 2011, and **Xeon E3-1200 v2/v3** (LGA 1155/1150), are **unbuffered-only** — no 32GB unbuffered DDR3 exists, so 32GB is impossible there (that's the "32GB blocked" pitfall below).
- No 32GB **unbuffered** DDR3 exists at all; 32GB DDR3 is only RDIMM or LRDIMM. Do not let the E3 UDIMM-blocked rule leak onto the E5 fleet.

**⚠️ Pitfall — 32GB UDIMMs Blocked by CPU IMC:**
The Xeon E3-1200 v2/v3 IMC only supports up to 8Gb die density. 32GB UDIMMs (16Gb chips) will NOT POST. Maximum RAM per board is 64GB (4x16GB DDR3 ECC UDIMM). No BIOS workaround exists.

**⚠️ Pitfall — DDR4 Speed Variants Matter:**
DDR4-2133 for older platforms (Dell OptiPlex, X11SSL-F). DDR4-2400 for newer platforms (K11 Alpha, Ryzen-based mini PCs). Do not mix speeds — the system will downclock to the slowest module. Buy matching speed for each platform.

## Pattern: 4U Chassis for Dual/Triple GPU Workstations

**When:** Sourcing 4U rackmount chassis for LGA 2011 X79 boards with dual or triple GPU configurations

### Chassis Decision Framework

| Scenario | Recommended Chassis | Why |
|----------|---------------------|-----|
| **Dual GPU (2 GPUs per system)** | **Supermicro SC846** ✅ | PSU included (dual redundant Platinum 1200W), 24x drive bays, enterprise-grade, ~$400-500 used/refurb |
| **Triple+ GPU (3+ GPUs per system)** | **OCG4660-4H12-C** | 11x PCIe slots, purpose-built multi-GPU cooling, CRPS redundant PSU support (1300W-2700W+), ~$350-450 |

**SC846 for LGA 2011 builds:** 4U rackmount, dual redundant Platinum PSU (1200W), 24x 3.5" drive bays, ~$400-500 used/refurb incl. PSU and rails. Best value for dual-GPU configurations.

**OCG4660-4H12-C for multi-GPU density:** 4x dual-slot GPUs (335mm max), 11x PCIe slots, CRPS redundant PSU support (1300W-2700W+), push-pull fan configuration. Best for 3+ GPU configurations.

**⚠️ Pitfall — GPU Length in 4U Chassis:**
Before purchasing GPUs for a 4U chassis, verify the maximum GPU length supported. The OCG4660-4H12-C supports up to 335mm. The SC846 has 7x full-length PCIe slots — verify GPU length fits. Always check the chassis spec for GPU clearance before buying GPUs.

**⚠️ Pitfall — Proprietary PSU Mounts:**
Rackmount cases often use proprietary PSU mounts. Verify the PSU is compatible with the specific rackmount case's PSU interface (standard ATX PSU may need a mounting adapter). The SC846 includes dual redundant Platinum PSUs — no separate PSU purchase needed.

**Critical Rule — Never Assume Case Form Factor:**
The X11SSL-F is a Micro-ATX motherboard. It fits in 2U or 4U rackmount server cases. Do NOT assume tower compatibility. If the case spec was given to someone else (Mavity, Meghan), look it up in the conversation history rather than guessing. Always confirm the exact case specification — 2U rackmount or 4U rackmount — before ordering components.

## Pattern: Single-Socket GPU Node (X9SRI, 2U, 4 GPUs)

**When:** Building dense GPU inference nodes where CPU is just orchestration and GPUs do the work.

**Platform:** Supermicro X9SRI-F (single socket, LGA2011, C602 chipset, 4-5 PCIe x16 slots, IPMI).

| Component | Spec | Notes |
|-----------|------|-------|
| Motherboard | Supermicro X9SRI-F | Single socket, 8x DDR3 RDIMM slots, 4-5x PCIe x16 |
| CPU | E5-2650 v2 (16C/32T) | Already owned, 95W TDP |
| GPU | Tesla M40 24GB or Titan X Pascal | Blower cooler, 2U compatible |
| RAM | 256GB DDR3 ECC RDIMM (8x32GB) | Max per board |
| PSU | 1600W server PSU | 4x 250W GPUs = 1000W GPU draw |
| Chassis | 2U rackmount | Blower exhaust, dense |
| GPUs per node | 4 | Max for 2U with blower cards |
| Penny instances | 4 on GPU + 6-8 in RAM | 256GB RAM supports both |

**Key insight:** Single-socket boards maximize GPU:CPU ratio. Each CPU feeds 4 GPUs instead of sharing 2 CPUs across 2-3 GPUs. For inference workloads where GPUs do the compute and CPUs just orchestrate, this is the optimal ratio.

**Titan X Pascal vs M40 for 2U:**
- Titan X Pascal: blower cooler, 250W, fits 2U, GDDR5X, ~20-50 tok/s for Penny
- M40: passive cooler, needs 4U chassis airflow, GDDR5, ~10-20 tok/s
- Titan X Pascal at $150 is the target for 2U dense nodes
- M40 at $40-80 is the budget option but requires 4U

**⚠️ Pitfall — M40 is 12GB only.** There is no 24GB M40 variant. If a build spec says "M40 24GB," it's either a P40 (24GB, Pascal) or a documentation error. Verify against actual hardware before ordering.

**⚠️ Pitfall — 2U GPU density requires blower coolers.** Passive cards (M40, K80) need 4U+ chassis airflow. Blower cards (Titan X Pascal, Tesla P40) exhaust rear and fit 2U. Don't mix passive GPUs in a 2U chassis.

**Critical Rule — Print Output Directly:**
When the user needs to copy content to paste into another tool (Gemini, etc.), print it directly in the terminal. Do not write it to a file and tell the user to copy from the file. The user cannot always copy from md files in their environment.

**Critical Rule — CPU IMC Memory Limit:**
The Xeon E3-1230 v6's integrated memory controller only supports up to 8Gb die density. This means:
- 32GB UDIMMs (16Gb chips) will NOT POST — hard silicon limitation, not a QVL omission
- Maximum RAM is 64GB (4x16GB DDR4 ECC UDIMM) — LOCKED, not negotiable
- No BIOS setting, firmware update, or workaround can bypass this
- To get 128GB, step up to C242/C246 chipset with Coffee Lake Xeon E-2100/2200 series

**Build Spec (64GB RAM — LOCKED):**
| Component | Spec | Notes |
|-----------|------|-------|
| Motherboard | X11SSL-F (Micro-ATX, C232 chipset, DDR4-2400) | IPMI 2.0 on -F version only |
| CPU | Xeon E3-1230V6 (4C/8T, 72W TDP) | No integrated GPU; relies on IPMI/VGA |
| RAM | 64GB (4x16GB DDR4 ECC UDIMM) — LOCKED | 32GB UDIMMs blocked by CPU IMC. UDIMM only — RDIMM will not POST |
| Penny CPU Instance | 4 vCPUs, 14 GB RAM | 24/7 anchor workload, last to shut down |
| Penny GPU Instance | RTX 3060 12GB dedicated VRAM | GPU-accelerated inference, separate from CPU instance |
| PSU | PWS-665-PQ (665W 80+ Bronze) | For SC842TQ-665B case |
| PSU | PWS-665-PQ (665W 80+ Bronze) | For SC842TQ-665B case |
| PDB | PDB-PT823-2824 or PDB-PT523-2824 | Front panel controller |
| Storage | 1x128GB NVMe SSD (boot, inventory) + 4x 2.5" laptop HDDs (secondary only) | SATA3, onboard Intel C232 controller (6x ports). No HBA needed. NVMe for boot/Proxmox/LXC/Penny VM. Laptop HDDs (250GB+320GB each, wiped & formatted) for backup, scrape archive, ISOs ONLY — 5400 RPM lacks IOPS for primary storage |
| Case | SC842TQ-665B (4U rackmount) | Spacious, quiet, confirmed by Gemini |
| Purpose | Shared ecosystem resource machine | Hosts Penny (LLM inference VM, 24/7 anchor) + LXC services (n8n, SearXNG, pgvector, Nginx/Tailscale, Redis, A2A Hub, LiteLLM) |
| IPMI | AST2400 BMC (on -F version only) | HTML5 KVM over LAN, default creds ADMIN/ADMIN |
| PCIe | 3.0 x8/x8/x4 | |
| BIOS | VT-d enabled, C-States disabled, EIST disabled | CPU passthrough to Proxmox |
| Proxmox | CPU passthrough (Type=host), no ballooning for Penny | 4 vCPUs pinned to Penny VM |

**Build Approach — Chassis Harvesting:**
Buy a Supermicro chassis, pull existing components, swap in desired parts, reuse PSU and fans. The chassis form factor (2U vs 4U) and specific model number remain open considerations — but SC842TQ-665B (4U) is the confirmed recommendation.

**Purpose/Mission — Shared Infrastructure Layer (Node Echo):**
The X11SSL-F is Node Echo — the shared ecosystem infrastructure layer. Everything used by more than one domain/agent lives here. Penny runs in two instances: CPU (4 vCPUs, 14 GB, 24/7 anchor) and GPU (RTX 3060 12GB, GPU-accelerated inference). Remaining capacity hosts shared infrastructure services and migrated agents (Mavity, Lyra). Node Zero/VPS is decommissioned; all services migrated here. K11 Alpha sheds shared services to Node Echo.

**Services on Node Echo (X11SSL-F):**
- Penny-CPU VM (4 vCPUs, 14 GB) — 24/7 anchor, Ollama + Q6_K model + Tailscale
- Penny-GPU VM (1 vCPU, 4 GB, RTX 3060 12GB passthrough) — GPU inference, Ollama + Tailscale
- n8n (LXC) — workflow automation
- SearXNG (LXC) — search aggregator
- PostgreSQL+pgvector (LXC) — database backbone
- Nginx/Tailscale (LXC) — reverse proxy / VPN
- Frigate (LXC) — NVR + camera detection pipeline (Coral TPU accelerated)
- Redis — caching/message queue (host)
- A2A Hub — agent communication backbone (host)
- Mavity — Hermes agent (host)
- Lyra — custom watchdog (host)
- Project manager + workflow scripts (host)
- Coral TPU USB — Frigate camera person detection (Node Echo, front door + garage Wyze Cams)

**Secondary Storage (laptop HDDs — 4x 2.5", 250GB+320GB each, wiped & formatted):**
- Backup targets for Proxmox snapshots and LXC container backups
- Scrape data archive (raw HTML, JSON logs, downloaded PDFs)
- ISO & LXC template repository
- **Do NOT use for primary storage** — 5400 RPM lacks IOPS for database workloads and VM boot

**NOT on Node Echo:**
- Entire DealsDesk agent (all sub-agents, code, non-shared resources) → Precision 3620 tower
- AnythingLLM → Precision 3620 tower

**K11 Alpha retains:** Altair agent, Meghan agent, Brian's direct work environment

**Reference:** `references/x11ssl-f-shared-infra.md` — detailed deployment notes, resource budget, and service estimates for the X11SSL-F shared infrastructure layer.

## Pattern: Android Emulation Infrastructure (Waydroid / Redroid)

**When:** Building a dedicated machine for running multiple Android emulator instances (Waydroid, Redroid) as part of the ecosystem — mobile app testing, automation, mobile lead enrichment, or mobile workload isolation.

### GPU Acceleration Clarification (CRITICAL — Do Not Assume)

**Waydroid** can run without GPU acceleration using software rendering (llvmpipe). It will be slower, but functional for headless/background tasks (testing, automation, scraping). GPU passthrough makes it usable for interactive UI.

**Redroid** uses QEMU/KVM virtualization. GPU acceleration is practically required — without it, the Android UI is unusable (laggy, stuttering). GPU passthrough is mandatory for Redroid to be worth running.

**USB video chip alternative:** For headless Waydroid instances, a USB-connected video chip can provide display output without a dedicated GPU. This is a cost-effective approach when the primary use case is background automation rather than interactive Android UI. The USB video chip handles display rendering while the host CPU does the compute work.

**Do not assume GPU acceleration is required for all Android emulation.** The workload determines the hardware requirement — headless Waydroid instances need CPU + RAM, not GPU.

### Resource Requirements per Instance

| Resource | Waydroid (headless) | Waydroid (interactive) | Redroid |
|----------|---------------------|------------------------|---------|
| RAM per instance | 2-4 GB | 4-8 GB | 4-8 GB |
| CPU cores per instance | 2 | 2-4 | 2-4 |
| GPU required? | No (software rendering) | Yes (GPU passthrough) | Yes (GPU passthrough) |
| Storage per image | 10-15 GB | 15-20 GB | 10-15 GB |
| Network | 2.5GbE+ | 2.5GbE+ | 2.5GbE+ |

### Hardware Approach for "Tons" of Instances

For 4-8+ concurrent Android emulator instances:
- **CPU:** 8-16+ cores (AMD EPYC/Threadripper or used Xeon W-series)
- **RAM:** 64-128 GB (4-8 GB per instance + host overhead)
- **GPU:** Optional for Waydroid headless; required for Redroid or interactive Waydroid. USB video chip as cost-effective alternative for headless Waydroid
- **Storage:** 100-200 GB NVMe for Android images
- **Network:** 2.5GbE+ for container communication

**This is a separate machine from Node Echo.** Node Echo (X11SSL-F) is tuned for LLM inference (Penny) + shared infrastructure. Android emulation would starve Penny and all host services.

### USB Video Chip Approach

For headless Waydroid instances that need display output (e.g., for capture/recording):
- USB-connected video capture chip or USB display adapter
- Lower cost than dedicated GPU
- Sufficient for non-interactive use cases (testing, automation, recording)
- Does not compete with Penny's GPU resources

**Coral TPU USB — NOT for Android emulation.** The Google Coral TPU USB (listed in the Fridley hardware spec) is deployed on Node Echo (X11SSL-F) for Frigate camera person detection — front door, garage, and other Fridley cameras. It is a TensorFlow Lite accelerator for ML inference, not a GPU. It does NOT provide GPU acceleration for Android emulators. Do not confuse the Coral TPU with a GPU for emulation purposes.

**Pitfall — Do not put Android emulation on Node Echo.** The X11SSL-F has 3 CPU threads + ~45 GB RAM shared across Penny (24/7 anchor), host services, and agents. Android emulators would starve the entire ecosystem. Use a separate machine.

## Pattern: Cross-Reference DealsDesk Lot Records

**When:** Identifying hardware Brian has recently acquired or deployed — especially when he references quantities ("26 CPUs"), lots, or purchases you don't have in local inventory.

**Process:**
1. Check DealsDesk `cpu-lot-hunting.md` and `cpu-lot-recovery-math.md` references (under `dealsdesk/skills/deal-desk/price-intelligence/references/`)
2. Check DealsDesk `home/INVENTORY_STATUS.md` for current owned quantities
3. Check DealsDesk session dumps for recent purchase discussions
4. Check the main `INVENTORY.md` and `PROCUREMENT_ANALYSIS.md`

Brian tracks CPU lots through DealsDesk — recycler listings, recovery math, and allocation decisions (Altair ecosystem builds vs DealDesk revenue). If a hardware reference doesn't match known inventory, DealsDesk lot records are the first place to look.

**Key Lot on File:**
- 26x Mixed i3 lot: i3-3220, i3-6100, i3-8100, i3-9100, i3-8350K, i3-4160, i3-4170 from iGreen Electronics ($54 total). Hidden gem: i3-8350K (Coffee Lake, LGA1151, 300-series chipset). Best chip kept for SBOS/Lyra deployment.

## Pattern: Full Node Evacuation & Migration Planning (NEW — Aug 10, 2026)

**When:** Moving all workloads off a node to repurpose it (e.g., K11-Alpha → pure inference).

**Phase 1 — Audit everything on source:**
```bash
systemctl list-units --type=service --state=running --no-pager
ps aux --sort=-%mem | head -25
crontab -l | wc -l
psql -c "SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database ORDER BY pg_database_size(datname) DESC;"
```

**Phase 2 — Categorize & map to targets:**
- HEAVY: enrichment pipeline (4+ Firefox, MSV, ThatsThem, people enrichers) — 15-20 processes, 6-8GB RAM
- MEDIUM: agent gateways (20+ Oliabo city scouts) — lightweight Hermes processes
- LIGHT: infrastructure (watchdog, health checks, cron, A2A hub, Redis)

Track via `inv_builds` with `build_stage='DEPLOYED'` + `is_active_utility=true`. Populate `spec_json` and `assigned_workloads` (JSONB array). Use status fields: `PENDING_INSTALL` (no OS), `PENDING_DRIVE` (no disk), `READY`, `ACTIVE`.

**Phase 3 — Execute in dependency order:**
1. Postgres first (blocker — all agents depend on it). 200GB+ DBs dictate timeline.
2. AnythingLLM second.
3. Agent gateways third.
4. Cron jobs last (repoint connection strings after DBs move).

**Phase 4 — Verify:**
Repoint ALL connection strings (agents, cron, systemd, .env). Verify writes on target. Keep source read-only 24h.

**Pitfall — Cross-node SSH with Tailscale:** May fail with user keys. Try `root` + the node's SSH key (e.g., `~/.ssh/altair_nodezero`). Use `-o StrictHostKeyChecking=accept-new` for first connection.

## Common Mistakes
- **⚠️ K11 GPU REALITY (Aug 2026): K11-Alpha and K11-Bravo have Radeon 780M integrated graphics ONLY — no discrete GPU. Inference is 100% CPU.** Do NOT reference RTX 3060 on K11 systems. The RTX 3060 exists only in X11SSL-F (Node Echo) as a PCIe card. K11 inference is CPU-bound: `ollama ps` shows 100% CPU.
- **⚠️ DON'T DEFAULT TO LGA 2011 (Jul 2026):** Brian called this out directly — "did you pick this just because you know I like these components?" When spec'ing a new build, evaluate the platform from scratch against the workload. For multi-GPU inference with modern cards (MI50, etc.), Rome EPYC 7xx2 is the right answer — PCIe 4.0, ReBAR support, 128 lanes. LGA 2011 is for DDR3-era budget builds, not the default for every server.
- **⚠️ NEVER EPYC 7xx1 (Naples):** Brian's mandate: "we are avoiding completely, the epyc 7xx1 line. we are doing 7xx2 right now instead." Rome (7xx2) minimum for all EPYC builds. Naples had too many issues.
- **Rome I/O Die Rule:** All 7xx2 chips share the same I/O die. A $45 7252 has identical PCIe/memory controller as a $600 7742. For inference-only, buy the cheapest dual-socket Rome CPU. Save the money for GPUs.
- **PSU compatibility:** Rackmount cases often use proprietary PSU mounts. Verify the PSU is compatible with the specific rackmount case's PSU interface (standard ATX PSU may need a mounting adapter).
- **DDR4 speed mismatch:** DDR4-2400 is the maximum supported speed on X11SSL-F. Buying faster modules (e.g., DDR4-2666) will downclock to 2400. Buy DDR4-2400 to avoid confusion.
- **F vs non-F:** The -F suffix means no integrated GPU. For a headless server build, this is correct. For a workstation with display output, use the non-F version.
- **IPMI on -F only:** The AST2400 BMC is only on the -F version. If you need remote management, get the -F.
- **32GB UDIMMs:** Will NOT work on X11SSL-F or any E3-1200 v5/v6 platform. CPU IMC hard limit at 8Gb die density. No workaround.
- **Writing specs to files for user to copy:** Always print content directly in the terminal. Users may not be able to copy from md files in their environment.
- **Assuming GPU acceleration is required for all Android emulation:** Waydroid runs fine with software rendering for headless instances. Only Redroid and interactive Waydroid need GPU passthrough. The USB video chip is a cost-effective alternative for headless display output.
- **Pitfall — Do not put Android emulation on Node Echo.** The X11SSL-F's remaining pool (3 CPU threads, ~45 GB RAM) is shared across Penny, host services, and agents. Android emulators would starve the entire ecosystem. Use a separate machine.

- **⚠️ LGA 2011 DDR3 ECC RDIMM Urgency:** 4 LGA 2011 motherboards coming, needing 64GB each (4x16GB DDR3 ECC RDIMM per board). Total: 16x 16GB DDR3 ECC RDIMM. Used price ~$20-35 each. Total ~$800-1,400. URGENT — source immediately on eBay.

- **⚠️ 4U Chassis for Dual/Triple GPU LGA 2011:** Recommended OCG4660-4H12-C or Supermicro SC846 with 1200W 80+ Titanium PSU. 4 systems total ~$2,400-$3,600. Verify GPU length clearance (OCG4660-4H12-C supports up to 335mm).

## Pattern: DDR5 Mini PC CPU Inference Pattern (NEW)


---


## Pattern: Aoostar 6-Node MACO Cluster with Distributed Inference (NEW — Sep 2026)

**When:** GPU capacity is saturated and you need both high-volume 7B throughput AND occasional 70B quality gates.

**Hardware:** 6× Aoostar24-680m-a/b + 8-port 10 GbE switch (~$3,600–$4,400)

**Dual-Mode Operation:**
- **Mode 1 (Default):** 12-worker Penny (Qwen2.5-7B-Q6_K) data-parallel — 720 tasks/hr
- **Mode 2 (Batch):** Atlas (Qwen2.5-72B-Q6_K) model-parallel via distllama — 2.5–4 tok/s, 4k ctx

**Key References:**
- `references/aoostar-6node-cluster-plan.md` — Full cluster spec, deployment checklist, cost
- `references/distributed-inference-patterns.md` — Software patterns, model fit tables, mode switching, router logic

**Atlas Exclusive Capabilities (≥95% where smaller models fail):**
1. Multi-step Lead Reasoning
2. Complex Schema Enforcement (15+ fields, nested, conditionals)
3. Cross-Source Entity Resolution
4. Nuanced Lead Tiering (10 tiers)
5. Sophisticated Scam Detection (7 classes)
6. New Vertical Schema Teaching (1-shot)
7. Multi-Source MSV Canonicalization
8. Email Thread Action Extraction (4k ctx)
9. Competitive Intel Synthesis
10. Financial Estimation from Sparse Data

**Operational Constraints:**
- Mutually exclusive modes (VRAM conflict)
- 45s mode switch downtime
- 10 GbE mandatory for Q6_K (2.5 GbE bottlenecks)
- Weekly batch window: Sat 2am-6am

**When:** GPU capacity is saturated and CPU inference can handle overflow batch workloads.

**Target machines:** GMKtec K12 barebone (~$250-275) or FIREBAT MN56 (~$275).

| Spec | GMKtec K12 | FIREBAT MN56 |
|------|-----------|--------------|
| CPU | Ryzen 7 H255/8745HS | Ryzen 8745HS (Zen 4) |
| GPU | Radeon 780M | Radeon 780M |
| RAM | 128GB DDR5 (2x64GB SODIMM) | 96GB DDR5 (2x48GB SODIMM) |
| Network | 2x 2.5GbE | 2x 2.5GbE |
| Ports | Oculink, USB4 | Oculink |
| Barebone Price | ~$250-275 | ~$275 |
| Use Case | CPU inference overflow, batch discovery | Budget single-machine CPU inference |

**⚠️ Pitfall — DDR5 SODIMM Pricing Surge (Jul 2026):** 64GB DDR5 SODIMM kits are ~$520-535 each, not ~$90-110 as previously estimated. The 2026 AI memory demand has driven DDR5 SODIMM prices up 5-6x. This means the K12 barebone cost ($359.99) plus 2x64GB DDR5 SODIMMs (~$1,040-1,070) makes a fully-configured K12 with 128GB RAM cost ~$1,400-1,430 — comparable to an EVO-X1 128GB/2TB at $1,699. Factor DDR5 SODIMM costs into all barebone procurement calculations. See `references/procurement-analysis-july2026.md` for full breakdown.

**Procurement strategy:** Two-wave approach — Wave 1: buy 2 K12's at ~$1,100/pair (128GB DDR5). Wave 2: buy 2 more at ~$250/machine (64GB DDR5). Scale to 4+ CPU inference machines over time.

**⚠️ Pitfall — DDR5 SODIMM Cost Limits Machine Count:** DDR5 SODIMM pricing has surged 5-6x in 2026. 64GB kits are ~$520-535 each. Two K12's with 64GB each costs ~$1,840-1,870 total (barebones + RAM). This is more expensive than an EVO-X1 128GB/2TB at $1,699. Factor DDR5 SODIMM costs into all procurement calculations. See `references/procurement-analysis-july2026.md` for full breakdown.

**Model fit:** Qwen 3.6-35B-A3B Q4/Q6 on CPU. MoE model with 3B active params per token — CPU inference is slower but adequate for batch processing.

**When to use CPU inference:**
- Batch discovery tasks (not real-time)
- Overflow when GPU capacity is saturated
- High-scale discovery workloads that don't need GPU acceleration
- **Assuming storage specs without verifying actual inventory:** Always check what hardware is actually on hand before spec'ing storage. Gemini may return placeholder values (e.g., "1 TB HDD") that don't match real inventory. Verify part numbers, capacities, and drive types against actual hardware. 5400 RPM laptop HDDs are acceptable for secondary/cold storage only — they will cripple Proxmox primary storage performance (PostgreSQL IOPS, VM boot times, model loading).

## Pattern: Postgres Server Migration (Shared → Dedicated Hardware)

**When:** Moving PostgreSQL off a shared machine (K11) onto dedicated server hardware (DL380, R730xd).

**Assessment phase (on source machine):**
```bash
# Find the monster databases
psql -c "SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database ORDER BY pg_database_size(datname) DESC;"

# Check what's actively running
ps aux --sort=-%mem | grep postgres
ps aux | grep "idle in transaction"  # Connection leaks
```

**Decision framework:**
- One 242GB database slows the dump. Sub-2GB databases move in minutes.
- Postgres on bare metal beats Proxmox VM for DB workloads. Hypervisor eats 2-3GB RAM, adds latency.
- One DL380 can host ALL databases. Don't over-split — most DBs are tiny.
- HDD-bound servers work fine when RAM cache (128GB) covers the working set.

**Migration approach:**
1. `pg_dumpall` on source → pipe over tailscale → restore on target
2. Large DBs (200GB+) are the bottleneck — expect hours
3. Repoint all agent connection strings from `localhost` to target's tailscale IP
4. Verify writes land on new server before shutting down source PG
5. Keep source PG read-only for 24h before final shutdown

**Pitfalls:**
- **Check DB sizes FIRST.** Surprise 242GB databases break migration timelines.
- **Freeze schema changes** during dump/restore window.
- **Audit ALL connection strings** — agents, cron jobs, scrapers, systemd services all have hardcoded hosts.
- **Don't assume all databases are small.** `people_unified` was 242GB on K11 — the other 19 DBs combined were under 2GB.

## Pattern: Fleet Inventory Reference

**When:** Any hardware conversation. Before spec'ing builds or assigning roles, check what exists.

Full ecosystem hardware inventory at `references/fleet-inventory-aug2026.md`. Update after every hardware conversation.

**Key domain facts (Aug 2026):**
- **nc-ph** is node gamma — Epyc server. NOT a mini PC. Do not confuse with M700/foxtrot class machines.
- **DL380 Gen8** confirmed: 2x E5-2670 V2 (20C/40T), 128GB DDR3, P420 RAID, 2x 1TB HDD, 2x 750W PSU.
- **DL360p Gen8** is the DealsDesk memory-upgrade target — separate from the DL380s.
- **Node-zero** (srv1485029) hosts A2A hub + SearXNG. No AnythingLLM on node-zero — it's on K11 only.
- **AnythingLLM on K11** is SQLite-backed. The Postgres `anythingllm` DB is a stale shadow — do not use it.
- **Planned:** Postgres → DL380 #1, DealsDesk DB → Precision 3620, scraping → M700 Tiny.

## Pattern: Build Tracking — Never Search Twice

**When:** Any hardware conversation with Brian. Load BUILD_TRACKER.md at session start.

**System:**
- `/home/successbrian/BUILD_TRACKER.md` — living document, one file, all builds
- `dealsdesk_inventory.db` — DealsDesk's SQLite database, inventory items + sourcing pipeline
- Every build conversation updates the tracker. Every priced component gets an eBay item number and URL.

**Tracker columns per build:** CPU, status, $ spent, $ remaining, priority (1-5)
**Detail sections per build:** Component table with picks, prices, eBay numbers, status markers (✅ IN HAND / ⏳ NOT ORDERED / ❌ NOT PRICED / 📦 ORDERED)

**After every hardware conversation:**
1. Update BUILD_TRACKER.md with new pricing, decisions, or status changes
2. Log decisions in the DECISION LOG section
3. Save build-specific spec files to `/home/successbrian/.hermes/profiles/dealsdesk/home/`

**If Brian references a build you don't recognize:** Check DealsDesk `cpu-lot-hunting.md`, `cpu-lot-recovery-math.md`, `home/INVENTORY_STATUS.md`, and DealsDesk session dumps BEFORE asking him to repeat himself.

## Pattern: Pricing That Actually Works

**Priority order (from this session, Aug 1 2026):**
1. **PicClick via curl** — `curl -s "https://picclick.com/?q=..."` — eBay aggregator, returns real listings. ONLY method that worked today.
2. **Delegate to dealsdesk** — spawn subagent with web+terminal toolsets, not browser (browser sandbox had no network)
3. **Training data fallback** — market reference prices from agent knowledge, clearly labeled as estimates
4. **Manual eBay** — provide search strings and trusted sellers for Brian to verify

**When scraping fails:** State it honestly. "These are market reference prices, not verified listings." Never present estimates as live data.

**Trusted sellers (pre-vetted, 99%+ feedback):** TechMikeNY, SaveMyServer, ServerSupply, PCSP, UnixSurplus, GarlandComputer, TheServerStore

## Pattern: Redis Elimination — A2A Replaces Inter-Agent Queue (NEW — Aug 10, 2026)

**When:** Removing unnecessary infrastructure during node evacuation.

**Finding:** `redis-server`, `redis-bridge.service`, and `redis-inbox-a2a-bridge.py` were routing Altair↔DealsDesk messages through Redis pub/sub. The A2A hub already handles message send, queueing, and delivery natively — Redis was redundant plumbing. Eliminated all three: stopped services, disabled units, removed unit files, killed processes. Port 6379 cleaned. A2A direct messaging verified working.

**Elimination:** `sudo systemctl stop/disable redis-bridge redis-server` → `pkill redis-inbox-a2a-bridge` → verify no redis processes, no port 6379 → `systemctl daemon-reload`.

**Pitfall:** Check what ELSE uses Redis before nuking. In another ecosystem, both bridges were redundant with native A2A messaging. Another service (`redis-inbox-a2a-bridge.py`) was also consuming. Verify no other dependents.

## Pattern: Consumer Chip as Headless Server (i3-8350K)

**When:** Deploying a consumer CPU (no ECC, dual-channel only) as a 24/7 rack server for SBOS, Lyra, databases, and light CPU inference.

### Bare-Metal Inference Appliance (NEW — Aug 2026)

**When:** Converting an Aoostar MACO or similar mini PC into a zero-bloat, 24/7 LLM inference appliance. The machine runs llama.cpp with HIP (for AMD iGPU) or CUDA (for NVIDIA), nothing else.

**Strip-down script:** `/home/agents/workspace/aoostar24-680m-a-strip.sh` — 12-step build from fresh Ubuntu 24.04 Server minimal to production inference appliance.

| Step | Action | Impact |
|------|--------|--------|
| 1 | Remove desktop, snap, GUI apps | ~2 GB disk, ~1 GB RAM |
| 2 | Disable & mask 30+ systemd services | ~500 MB RAM, CPU cycles |
| 3 | Kernel params: swappiness=1, network tuning, security | Memory pressure down, latency down |
| 4 | CPU governor = ondemand (Option C); Performance governor = legacy | Cool idle, full boost on demand |
| 5 | Journald: 200 MB max, 3-day retention, volatile | Disk I/O down, RAM down |
| 6 | Core dumps disabled | No OOM from crashes |
| 7 | Audit subsystem disabled (audit=0) | ~100 MB RAM saved |
| 8 | Blacklist unused kernel modules | Kernel memory down |
| 9 | Remove old kernels, autoremove | ~1 GB disk |
| 10 | Install only required packages | Minimal attack surface |
| 11 | UFW: allow only Tailscale mesh + SSH | Security |
| 12 | Build llama.cpp with HIP, install systemd services | Production inference |

**Systemd hardening per worker (MemoryMax=7500M, CPUQuota=150%, Nice=-10, ProtectSystem=strict, etc.)**

**VRAM math (Aoostar24-680M-A, 24 GB LPDDR5X, 16 GB UMA):** Q6_K model = 6.5 GB, KV budget = ~0.75 GB per worker (q4_0) → 2 workers = 14.5 GB used, 1.5 GB OS buffer. System RAM after UMA carve = 8 GB.

**Key insight:** Strip-down doesn't increase peak tokens/sec (physics-bound: GPU compute + memory bandwidth are fixed). Real gain is **3-5x reliability/consistency**: 99.9% uptime vs 95%, <500ms p99 latency vs 2-5s, zero OOM kills.

**CPU Power/Heat Management:** User prefers cooler operation — see `references/aoostar-cpu-power-management.md`. Active choice (Aug 26 2026): **Option C** (PBO Curve Optimizer -15 all-core + ondemand governor). If unstable, fall back to Option A (Balance TDP + ondemand).

**Pitfall — Aoostar iGPU is integrated, not discrete.** The GPU shares system RAM (LPDDR5X). BIOS UMA carve-out is fixed at boot — cannot dynamically share. If OS pressure exceeds remaining system RAM, OOM kills llama.cpp workers.

**Safe co-located services** (fit in ~8 GB remaining RAM): Tailscale, SSH, node_exporter, thin N8N webhook proxy, log shipper. Everything else (PostgreSQL, Redis, full N8N, Docker) must live on the DL380 control plane.

---

**When:** Deploying a consumer CPU (no ECC, dual-channel only) as a 24/7 rack server for SBOS, Lyra, databases, and light CPU inference.

**Key constraint:** Dual-channel memory controller limits 128GB to 4x32GB UDIMM. No RDIMM support. No ECC. 32GB UDIMM sticks are rare and expensive (~$140-170/ea vs ~$25-35 for 16GB).

**Platform:** Z390 (or B365/H370) with 4 DIMM slots, integrated graphics output from CPU's iGPU, mATX for 2U fit. AVOID "gaming" boards (ROG, AORUS, RGB tax). Look for ASRock Z390 Pro4, MSI Z390-A PRO, Gigabyte Z390 UD.

**RAM budget for 128GB on consumer dual-channel:** ~$560-680 (4x32GB). This is 90% of build cost — factor it in before committing.

**Workload fit:** 4C/4T with 128GB RAM is ideal for memory-heavy, compute-light workloads: PostgreSQL databases, AnythingLLM, Redis, systemd daemons, cron schedulers, and multiple CPU-only LLM instances (3-4x Penny at 11GB each = 33-44GB). Leaves 40-50GB for OS + services.

**Pitfall — 32GB UDIMMs are NOT the same as server RDIMMs.** On a server platform you'd do 8x16GB RDIMM for half the price. Consumer chips can't use RDIMM. The i3-8350K is locked to non-ECC UDIMM — plan RAM cost accordingly.

## Reference
- `references/fleet-inventory-aug2026.md` — full ecosystem hardware inventory, active nodes, planned moves, PG database sizes
- `references/build-tracker-workflow.md` — full build tracking workflow, BUILD_TRACKER.md format, and DealsDesk integration
- `references/database-server-spec.md` — PostgreSQL production server spec (Dell R730xd, NVMe strategy, RAID, trusted sellers)
- `references/x11ssl-f-build-spec.md` — full X11SSL-F build spec with Node Echo deployment details, Coral TPU/Frigate, HDD inventory, and storage allocation pattern
- `references/x11ssl-f-shared-infra.md` — detailed deployment notes, resource budget, and service estimates for the X11SSL-F shared infrastructure layer
- `references/node-echo-migration.md` — Node Echo consolidation plan and migration steps
- `references/android-emulation-hardware.md` — Android emulation hardware specs, Waydroid/Redroid resource profiles, and USB video chip approach
- `references/aoostar-cpu-power-management.md` — PBO Curve Optimizer (active) + Balanced TDP fallback for cooler Aoostar operation
- `references/penny-8k-32k-deployment-aug2026.md` — penny (Qwen2.5-7B-Q6_K) deployment across Aoostar nodes: 8k/32k topology, llama.cpp config, N8N routing, VRAM math
- `references/aoostar24-680m-a-bare-metal-appliance-aug2026.md` — Aoostar24-680M-A bare-metal inference appliance: 12-step strip-down, systemd hardening, VRAM math, penny config
- `references/aoostar-6node-cluster-plan.md` — Aoostar24-680m 6-node MACO cluster with dual-mode: 12-worker 7B data-parallel + 96 GB VRAM pool for 70B model-parallel via distllama (Sep 2026)
- `references/distributed-inference-patterns.md` — Model-parallel inference on AMD iGPU clusters: distllama, llama.cpp RPC, model fit tables, mode switching, router logic (Sep 2026)
- `references/huananzhi-x79-dual-oem-boards.md` — Huananzhi X79-4D / Kllisre Dual X79-D4 OEM boards: 4 DIMM slots (2 per CPU), 128 GB max, dual-channel per CPU, DDR3L support
- `references/chinese-supplier-rfq-workflow-2026.md` — RFQ template, 2026 payment methods (Alipay+, WeChat Pay, CIPS, USDT), supplier vetting, red flags, shipping, post-receipt validation for Chinese server component procurement
