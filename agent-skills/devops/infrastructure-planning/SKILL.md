---
name: infrastructure-planning
description: "Research, price, and plan hardware procurement for the agent ecosystem using Gemini deep research + PostgreSQL tracking"
version: 1.1.0
tags: [hardware, procurement, research, pricing, gemini, postgresql]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Infrastructure Planning & Hardware Research

## Trigger
Use when: researching hardware purchases, comparing mini PCs/GPUs/servers, planning node expansion, tracking prices over time, or running deep research rounds with Gemini.

## Core Principle
**Never guess prices. Every price discussion starts from `altair.hardware_price_history` with verified purchases flagged.** Brian corrects guessed prices — only use real numbers.

## Research Methodology (The 20-Round Pattern)

1. **Pose 5-6 targeted questions per round** to Gemini (or Sonic)
2. **Store every finding** in `altair.research_insights` with category, key_findings array, actionable flag, and impact level
3. **Update hardware_targets** with new models, adjusted priorities, and notes
4. **Record prices** in `altair.hardware_price_history` with vendor, date, and on_sale flag
5. **Commit research** to `/home/dealsdesk/research/` as markdown files
6. **Build on previous rounds** — each round goes deeper based on what was learned

## Database Tables

- `altair.research_insights` — all Gemini findings (category, question, key_findings[], actionable, impact, build_plan)
- `altair.hardware_targets` — every machine/component we're tracking (category, make, model, igpu, max_ram, priority, target_role)
- `altair.hardware_price_history` — every price check with vendor, date, on_sale flag
- `altair.system_audit` — Gemini Forensic VP Battery results (12 questions, 4 pillars)

## Distributed Hosting Pattern
For capital-constrained labs, use cheap KVM VPS ($1-3/mo) for stateless/scraper workloads while keeping orchestrator local. N8N workflows can bridge A2A hub for cross-node coordination. See `references/distributed-node-architecture.md` for detailed strategy.

## Reference Files
- `references/r740xd-pricing.md` — Current R740XD pricing reference
- `references/r740xd-decision-matrix.md` — Decision matrix with completeness vs spread tradeoffs
- `references/hardware-valuation-sql.md` — SQL patterns and valuation multipliers for servers
- `references/distributed-node-architecture.md` — KVM scraper strategy and node role distribution
- `references/revenue-first-hardware-procurement.md` — Revenue-first procurement pattern (NEW)
- `references/hardware-documentation-workflow.md` — **Two-doc AnythingLLM pattern for hardware arrivals: Inbound Log + Bring-Up Checklist (Jul 19)**
- `references/evo-x1-specs.md` — EVO-X1 verified specs, pricing, and storage configuration
- `references/ddr5-pricing-july2026.md` — DDR5 pricing breakdown by form factor (Jul 2026 surge)
- `references/ddr5-sodimm-pricing-2026.md` — DDR5 SODIMM pricing by form factor (2026 memory surge)
- `references/evo-x1-specs.md` — EVO-X1 verified specs, pricing, and storage configuration
- `references/k12-procurement-strategy.md` — **NEW** K12/FIREBAT MN56 procurement strategy, two-wave buying plan, daily analysis workflow for DealsDesk
- `references/procurement-analysis-july2026.md` — **NEW** Full procurement analysis with market data, pricing comparisons, and decision frameworks (Jul 27, 2026)
- `references/procurement-checkpoint-aug8-2026.md` — Procurement checkpoint with live eBay inventory distribution, scenario calcs, and EVO-X1 vs K12 price parity verdict (Aug 8, 2026)
- `references/ecosystem-node-map-aug10-2026.md` — **NEW** 20-node ecosystem fleet map with specs, roles, drive inventory, and GPU reality check (Aug 10, 2026)
- `references/procurement-checkpoint-aug10-2026.md` — **NEW** Aug 10 checkpoint: eBay inventory grown to 873 listings (+12% in 48h), DDR5 SODIMM supply expanding, K12 8745HS URL 404 confirmed (H255-only), price increase banner still active, daily analysis cadence established, GMKtec site navigation quirks documented
- `references/procurement-checkpoint-sep17-2026.md` — **NEW** Sep 17 daily procurement: K12 at $359.99 sale (dropped from $379.99), EVO-X1 pivot confirmed again, all Wave1/Wave2/FIREBAT targets failed, DDR5 64GB SODIMM: 32 listings at $900-1500 range
- `references/gen10-value-analysis-aug12-2026.md` — **NEW** Gen8/9/10 comparison with live marketplace_listings + price_reference data. RAM arbitrage math on DL360 Gen10 at $426 with 256GB DDR4. Gen10 verdict: worth it only for primary DB server upgrade; Gen8 at $40 wins for everything else.
- `references/amd-igpu-cu-counts.md` — Verified AMD iGPU CU counts (680M=12 CU RDNA 2, 760M=8 CU RDNA 3, 780M=12 CU, 660M=6 CU) + the RDNA 3 dual-issue marketing-TFLOPS trap. GPU power order: 780M > 680M > 760M > 660M.
- `references/aoostar24-680m-a-deployment.md` — Complete deployment spec for Aoostar24-680M-A: penny-8k dedicated worker node (2× Q6_K, 8k ctx, q4_0 KV, llama.cpp, systemd, bloat elimination, monitoring)
- `references/huananzhi-x79-dual-oem-boards.md` — Huananzhi X79-4D / Kllisre Dual X79-D4 OEM boards: 4 DIMM slots (2 per CPU), 128 GB max, dual-channel per CPU, DDR3L support
- `references/aoostar-4node-cluster-plan.md` — Aoostar24-680m 4-node MACO cluster plan for penny-8k worker deployment (Sep 2026)
- `references/aoostar-6node-cluster-plan.md` — Aoostar24-680m 6-node MACO cluster with dual-mode: 12-worker 7B data-parallel + 96 GB VRAM pool for 70B model-parallel via distllama (Sep 2026)
- `references/distributed-inference-patterns.md` — Model-parallel inference on AMD iGPU clusters: distllama, llama.cpp RPC, model fit tables, mode switching, router logic (Sep 2026)
- `references/used-server-buying-economics-2026-09-11.md` — Buy the platform not the parts: RAM/drives are priced at market inside used servers (no discount to harvest); EPYC 7xx2 Rome = Gen10-era DDR4 value sweet spot; HP/Dell chassis swap = no, Supermicro SSI-EEB = yes.
- `references/llm-hardware-advice-verification.md` — Verify external LLM hardware recommendations: stale RAM pricing, node-role conflation, spec hallucination (LLM invents obscure mini-PC models), soft-cap vs hard-cap RAM ceilings (CPU IMC vs manufacturer BIOS), dual-2.5GbE-lives-in-NAS-tier, BGA NAS = zero PCIe, Linux SATA ALPM udev fix.

## Current Hardware Stack (July 2026)

### K11-Alpha 780M Inference Dedication
When K11-Alpha is dedicated to 780M inference only, other workloads migrate to:
- Training → EVO-X2 ($1,499, confirmed)
- Scrapers → KVM slices ($1-3/mo, geo-diverse IPs)
- DB → R740XD (pending DDR4 validation)
- See `references/k11-alpha-inference-dedication.md` for migration patterns.

### Agent vs Inference Node Separation (CRITICAL ARCHITECTURAL PRINCIPLE — Aug 2026)
**Inference nodes and agent nodes are SEPARATE. No agents run on inference nodes.**

| Tier | Nodes | Role | Workloads |
|------|-------|------|-----------|
| **Control Plane + Workers + DB** | **DL380-1**, **DL380-2** | Agent hosting | altair (orchestrator, A2A hub), meghan-alpha, vera, oliabo-edina, gotbackup, trafficstreemz, PostgreSQL primary/replica |
| **Gateway** | **Precision 3620** | dealsdesk ONLY | dealsdesk (scraping, eBay, Telegram, pricing, alerts) |
| **Cognitive Inference** | **K11-Alpha**, **K11-Bravo**, **F2** | Ollama (primary) | qwen2.5:14b, gemma4:12b, glm4:9b — meghan, dealsdesk cognitive calls |
| **Penny Inference** | **Aoostar #1**, **Aoostar #2** | Ollama (edge) | qwen2.5:7b ×4 total (penny:latest) — grunt workers via A2A |
| **Reserve Pool** | 15+ nodes (z240, asus-prime, optiplex, hp-prodesk, acer, custom, node-echo, m700-tiny) | Unassigned | Scraper/enrichment pool, backup, expansion |

**Routing:**
- Agents on DL380 → A2A → Inference nodes (K11/F2 for cognitive, Aoostars for penny)
- dealsdesk (Precision 3620) → A2A → K11/F2 for cognitive pricing
- penny workers distributed across Aoostar #1/#2 (2 each)
- K11-Alpha/Bravo: inference ONLY, no agents
- Aoostars: inference ONLY, no agents
- F2: inference ONLY, no agents

**Network:**
- Tailscale mesh between all nodes
- A2A hub on DL380-1 (port 18087)
- PostgreSQL on DL380-1 (primary) + DL380-2 (replica)
- Ollama APIs: K11/F2 on :11434, Aoostars on :11434 (Tailscale IPs)

See `references/agent-node-architecture-aug25-2026.md` for full decision record.

### Penny Cluster — Local-First Model Routing (Jul 26, 2026)

The ecosystem has transitioned to **local-first model routing** with penny (Qwen 2.5 7B Q6) as the base workhorse. Multiple K11/K12 machines can each run 2-4 penny instances simultaneously via UMA VRAM allocation in BIOS.

#### K11 Hardware (GMKtec K11 Barebone)

| Spec | Value |
|------|-------|
| CPU | Ryzen 7 8845HS (8C/16T) |
| GPU | Radeon 780M (12 CUs, 16GB dedicated VRAM) |
| RAM | 64GB DDR5-5600 (sweet spot — 780M UMA caps at 16-32GB shared) |
| Network | 2× 2.5GbE + WiFi 6E |
| Ports | 2× USB4, Oculink, 2× HDMI 2.1 |
| Price | $479 barebone |
| **Fully built cost** | **~$1,234-$1,684** (with 64GB DDR5 SODIMM at 2026 surge pricing + 1TB NVMe) |

⚠️ **DDR5 memory surge (2026) makes K11 fully-built cost $740-810 → $1,234-$1,684.** The EVO-X1 at $1,149.99-$1,399.99 (all-in, 1TB NVMe included) is now competitive or cheaper than building a K11 with 64GB RAM.

## K12 Hardware Specs (GMKtec K12)

| Spec | Value |
|------|-------|
| CPU | Ryzen 7 H255 (8C/16T, Zen 4/Hawk Point — the 8745HS SKU was discontinued; `/products/gmktec-k12-mini-pc-amd-ryzen-7-8745hs` returns 404; current K12 ships ONLY with H255) |
| GPU | Radeon 780M (12 CUs, 16GB dedicated VRAM) |
| RAM | 128GB DDR5-5600 sweet spot; 128GB max (2x64GB DDR5-5600) |
| Network | 2× 2.5GbE |
| Ports | Oculink, USB4 |
| Price | $379.99 barebone (gmktec.com Aug 2026 sale, regular $559.99; was ~$250-275 in 2025) |
| Max UMA VRAM | 16-32GB (780M caps at 16-32GB shared) |
**K12 vs K11:** The K12 uses a slightly slower CPU (Ryzen 7 H255 vs K11's 8845HS) but has the same 780M GPU and 128GB RAM sweet spot. At $379.99 barebone (Aug 2026), it is NOT the cheapest entry for penny inference — the M6 Ultra at $269.99 is cheaper. The 128GB DDR5 capacity makes it viable for CPU inference of larger models, but DDR5 SODIMM pricing ($550-915 for 64GB) makes building from barebone prohibitively expensive. **Pre-configured K12 64GB+1TB at $1,149.99 = same price as EVO-X1 32GB/1TB — EVO-X1 wins with 33% better GPU.**

#### X11SSL-F Hardware (Supermicro Rack Server) — Node Echo

| Spec | Value |
|------|-------|
| CPU | Intel Xeon E3-1230 v6 (4C/8T, 3.5GHz/3.9GHz turbo, 72W TDP) |
- **GPU:** None (no integrated GPU). PCIe x16 slot available but **NO GPU procured.** RTX 3060 was planned but never acquired — removed from spec Aug 10, 2026. Node Echo is CPU-only.
| RAM | 64GB DDR4 ECC UDIMM (4x16GB) — max, 32GB UDIMMs blocked by CPU IMC |
| Network | 2.5GbE + IPMI 2.0 (KVM over LAN) |
| Storage | 1x128GB NVMe SSD (boot, inventory) + HDDs (data) | SATA3, onboard Intel C232 controller (6x ports). No HBA needed. Additional NVMe SSDs and HDDs available in inventory |
| Price | ~$300-500 used (chassis + motherboard + CPU) |
| **Purpose** | **Node Echo — shared ecosystem infrastructure layer.** Everything used by more than one domain/agent lives here. Penny (anchor workload, 24/7) + shared LXC services + migrated services from Node Zero/VPS and K11 Alpha |
| **Node Role** | **Node Echo** — decommissioning Node Zero (VPS at 100.118.196.66), migrating all shared services here. Also pulling shared services from K11 Alpha. Full SuccessBrian OS stack. |

**GPU Rule — 12GB Minimum VRAM:**
- Whatever GPU goes in Node Echo, it must be 12GB or more
- Options meeting the rule: RTX 3060 12GB (~$250-300, 170W, native PCIe 3.0), ADA A2000 12GB (~$300-350, 60W, PCIe 4.0 backward compatible), RTX 4060 Ti 16GB (~$450-500, 160W, PCIe 4.0 backward compatible)
- RTX 4060 8GB does NOT meet the 12GB rule — excluded
- The X11SSL-F's x16 slot is PCIe 3.0; PCIe 4.0 GPUs are backward compatible and run at PCIe 3.0 x16 speeds

**⚠️ PITFALL — PCIe x8 Electrical Lanes on X11SSL-F:**
CPU Slot 6 on the Supermicro X11SSL-F is an x16 physical connector wired for x8 electrical lanes. A GPU installed in Slot 6 runs at PCIe 3.0 x8 (not x16).

- **Bandwidth:** PCIe 3.0 x8 caps bidirectional bandwidth at ~7.88 GB/s (vs ~31.5 GB/s on native PCIe 4.0 x16)
- **Impact:** For AI inference workloads, bus bandwidth only affects initial model/dataset loading. Once weights are in VRAM, CUDA/Tensor core execution is unbottlenecked.
- **GPU selection:** PCIe 4.0 GPUs work in PCIe 3.0 x8 slots (backward compatible). The RTX 3060 12GB is a valid choice for Node Echo.
- **Verification:** Check PCIe lane allocation with `lspci -vvv | grep -A 16 "PCIe"` and confirm the GPU is running at PCIe 3.0 x8 (not x16).

**EPYC 7xx3 (PCIe 4.0) GPU Procurement Pattern:**
EPYC 7xx3 Rome builds use PCIe 4.0 and procure GPUs on demand when requested. They are not pre-allocated. When Altair needs GPU-accelerated inference on EPYC hardware, the model provisioning request triggers a build request for an EPYC 7xx3 node with the appropriate GPU. The RTX 3060 is allocated to Node Echo (X11SSL-F) for the Penny GPU VM; EPYC builds get their own GPU allocation when needed.

**GPU Allocation Rule — NO GPUs in fleet (Aug 10, 2026):**\n- No dedicated GPUs exist in the ecosystem. All inference is CPU-only (Radeon 780M integrated, Ryzen 9 8945HS).\n- Node Echo (X11SSL-F): CPU-only. No GPU procured.\n- EPYC builds: GPU procured on demand when model provisioning request specifies GPU requirement.\n- The RTX 3060 was planned for Node Echo but never acquired — do not reference it as existing hardware.

**Node Echo Migration Plan:**
- **Node Zero/VPS** (100.118.196.66): decommissioned
  - Migrating to Node Echo: A2A Hub, n8n, LiteLLM, Redis, SearXNG, Mavity
- **K11 Alpha** (shared services migrating to Node Echo): Lyra (watchdog), project manager, financial aggregator, workflow scripts, PostgreSQL+pgvector, Nginx/Tailscale
- **K11 Alpha** (retained): Altair agent, Meghan agent, Brian's direct work environment
- **Full SuccessBrian OS stack** on Node Echo: all agents, all services, all infrastructure

**Precision 3620 Tower:**
- Entire DealsDesk agent (all sub-agents, code, non-shared resources)
- AnythingLLM

⚠️ **X11SSL-F (Node Echo) is CPU-only.** No GPU procured. Penny runs CPU-only. The X11SSL-F's value is in IPMI/BMC remote management, headless operation, and hosting supporting services.

**X11SSL-F vs K11/K12 for Penny inference:**

| Factor | X11SSL-F | K11/K12 |
|--------|----------|---------|
| Inference speed | CPU-only (AVX2), ~2-5 t/s | CPU-only (780M iGPU), ~5-10 t/s |
| Remote management | IPMI/BMC with KVM over LAN | None (no IPMI) |
| Headless operation | Designed for it | Designed for it |
| RAM | 64GB DDR4 ECC | 90GB DDR5 |
| Best role | Shared infrastructure — Altair + ecosystem services | Inference nodes |

#### EVO-X1 vs EVO-X2 Silicon Distinction (CRITICAL)

The EVO-X1 and EVO-X2 use **different** APUs and iGPUs. Do not confuse them:

| Machine | APU | iGPU | CUs | Max UMA VRAM | RAM | Price |
|---------|-----|------|-----|-------------|-----|-------|
| **EVO-X1** | Ryzen AI 9 HX 370 (Strix Point) | Radeon 890M | 16 | 64GB | 32/64GB LPDDR5X (soldered) | $1,149.99 (32GB/1TB) / $1,399.99 (64GB/1TB) |
| **EVO-X2** | Ryzen AI Max+ 395 (Strix Halo) | Radeon 8060S | 40 | **96GB** | 128GB LPDDR5X | $3,499.99 (128GB/1TB) |

The EVO-X2's Radeon 8060S (Strix Halo) has a 256-bit memory bus and can allocate up to 96GB UMA VRAM on 128GB configurations. The EVO-X1's Radeon 890M (Strix Point) has a 128-bit bus and caps at 64GB UMA VRAM.

⚠️ **Do not assign the EVO-X1's GPU (890M) to the EVO-X2.** They are different silicon. The 8060S is dramatically more capable (40 CUs vs 16 CUs, 256-bit vs 128-bit bus, 96GB vs 64GB UMA VRAM).

⚠️ **EVO-X1 has soldered RAM (32GB or 64GB LPDDR5X), not upgradable.** The K11/K12 have socketed DDR5 SODIMMs that can be upgraded. Do not compare them on RAM upgradability.

⚠️ **EVO-X1 includes 1TB NVMe and 2x M.2 slots (up to 8TB total) out of the box.** The K11 barebone at $479 has no RAM and no NVMe — a fully built K11 costs ~$740-810. Always compare total system cost, not just base board price.

#### BIOS VRAM Configuration by iGPU Tier

The UMA (Unified Memory Architecture) frame buffer is configurable in BIOS, but the maximum allocation depends on the iGPU silicon:

| iGPU | Architecture | Bus Width | Max UMA VRAM | Machines |
|------|-------------|-----------|-------------|----------|
| **Radeon 780M** | Phoenix/Hawk Point (RDNA 3) | 128-bit | 16-32GB | K11, K12, GEM12, UM890 Pro |
| **Radeon 890M** | Strix Point (RDNA 3.5) | 128-bit | 64GB | EVO-X1, AI X1 Pro, BOSGAME M6 |
| **Radeon 8060S** | Strix Halo (RDNA 3.5) | 256-bit | 96GB | EVO-X2, MS-S1 MAX, BOSGAME M5 |

⚠️ **The 780M cannot utilize 80-96GB of UMA VRAM.** Its 128-bit bus and 12 CUs cap the UMA frame buffer at 16-32GB regardless of total system RAM. Claims of 80GB+ UMA VRAM on 780M machines are incorrect — that ceiling applies to Strix Halo (8060S, 256-bit bus) and Strix Point (890M, 128-bit bus) silicon, not the 780M.

⚠️ **Do not assign the EVO-X1's GPU (890M) to the EVO-X2.** They are different silicon. The 8060S is significantly more capable (40 CUs vs 16 CUs, 256-bit vs 128-bit bus, 96GB vs 64GB UMA VRAM).

#### Penny Density per Machine (Corrected)

Each penny instance needs ~9GB VRAM at Q6 quantization. The 780M has 16GB dedicated VRAM, and UMA adds 16-32GB shared — enough for 1-2 instances per machine.

| Machine | Total VRAM (dedicated + UMA) | Penny Instances | Aggregate Throughput |
|---------|------------------------------|-----------------|---------------------|
| K11 (64GB) | ~32-48GB | 1-2 | 30-60 t/s |
| K12 (64GB) | ~32-48GB | 1-2 | 30-60 t/s |

#### Penny Cluster Architecture

When multiple K11/K12 machines are deployed, each runs its own Ollama instance with penny loaded. The A2A hub distributes grunt_work tasks across all penny instances.

**Scaling math**: 5 K11s × 2 penny instances = 10 concurrent penny workers. At ~30 t/s each, that's 300 tokens/sec aggregate for grunt_work tasks.

**Fault tolerance**: If a K11 goes down, the A2A hub reroutes its penny instances' work to remaining nodes. No single point of failure.

**Cost**: 5 K11s at $479 = $2,395 total. Running 10 penny instances 24/7 costs $0 in cloud API fees.

**See also**: `mlops/model-routing` skill for full escalation chain and local-first architecture details. See `references/k12-penny-cluster.md` for detailed K12 specs and cluster configuration.

### Confirmed Picks
- **EVO-X2 128GB ($3,499.99):** Strix Halo, Radeon 8060S (40 CUs, 96GB UMA VRAM, 128GB LPDDR5X). Best training node. 256 GB/s bandwidth.
- **EVO-X1 128GB/2TB** ($1,699 total, ~$1,399 barebones): Strix Halo, Radeon 8060S, 96GB UMA VRAM, 128GB LPDDR5X, 2TB NVMe. Best GPU-accelerated option. See `references/procurement-analysis-july2026.md` for full analysis.
- **M6 Ultra 32GB ($399):** Best inference node. Socketed DDR5 to 128GB. Can harvest RAM for other machines.
- **F5A barebones ($639):** Strix Point, socketed DDR5 to 128GB, Oculink.
- **M900 barebones ($539):** Budget Strix Point, 860M, Oculink + dual LAN.
- **K11 barebone ($479):** 780M, 64GB DDR5 sweet spot. Best value for penny inference nodes. Fully built (RAM + NVMe) ~$740-810.
- **FIREBAT MN56 barebone (~$275):** Ryzen 8745HS, 780M, OCuLink, dual 2.5GbE, DDR5 up to 96GB. Budget alternative for CPU inference nodes.
- **GMKtec K12 barebone ($379.99 sale, regular $559.99):** Ryzen 7 H255 (NOT 8745HS — discontinued), 780M, OCuLink, dual 2.5GbE, DDR5 up to 128GB. Pre-configured 64GB+1TB = $1,149.99 = EVO-X1 price. Barebone + SODIMM build is broken at current DDR5 prices.
- **GMKtec EVO-X1 Pro ($1,599.99 sale, regular $2,299.99):** Ryzen AI 9 HX 470, 890M, LPDDR5X. New Aug 2026. Higher-tier Strix Point.
- **GMKtec EVO-X3 ($3,799.99 sale, regular $4,100):** Ryzen AI Max+ 395, 8060S. New flagship above EVO-X2. Aug 2026.
- **FIREBAT MN56:** ⚠️ UNAVAILABLE (Aug 2026). Not found on firebatpc.com, Amazon, or eBay. Likely discontinued or China-only. REMOVE from active procurement targets.
- **GMKtec K12 128GB capability:** GMKtec markets the K12 as supporting up to 128GB DDR5 RAM (2x64GB SODIMMs). This makes it viable for Qwen 3.6-35B-A3B Q8 inference (35GB model + headroom for KV cache).

### Two-K12 CPU Inference Procurement Strategy — ⚠️ OBSOLETE (Aug 2026)

> **This strategy is obsolete.** DDR5 SODIMM pricing has 5-6×'d from the original targets. The barebone + SODIMM build model is broken. See `references/k12-procurement-strategy.md` for current EVO-X1 pivot strategy.

**Original targets (for historical reference only):**

**Wave 1: Buy 2 K12 barebones at ~$1,100/pair**
- Target: GMKtec K12 barebone with 128GB DDR5 (2x64GB SODIMM)
- Price target: ~$1,100 for 2x units ($550/machine)
- Each machine runs Qwen 3.6-35B-A3B Q8 (35GB) with ~93GB headroom for context
- Both machines serve as CPU inference nodes for bottleneck areas

**Wave 2: Buy 2 more K12 barebones at ~$250/machine**
- Target: GMKtec K12 barebone with 64GB DDR5 (1x64GB SODIMM)
- Price target: ~$250/machine ($500 total)
- Each machine runs Qwen 3.6-35B-A3B Q6 (26GB) with ~38GB headroom
- Combined with Wave 1: 4 CPU inference machines

**Alternative: FIREBAT MN56 single machine**
- FIREBAT MN56 barebone at ~$275 + 64GB DDR5 SODIMMs (~$200-250)
- Total: ~$550 for 1 machine
- Ryzen 8745HS (Zen 4), 780M, OCuLink, dual 2.5GbE
- 96GB DDR5 max, runs Qwen 3.6-35B-A3B Q6 (26GB) with ~70GB headroom
- Budget-friendly single-machine alternative

**Scaling goal:** Hope to snag another pair of K12's at ~$250 each and start the waiting game again, scaling to 6+ CPU inference machines over time.

**When to use CPU inference:**
- Batch discovery tasks (not real-time)
- Overflow when GPU capacity is saturated
- High-scale discovery workloads that don't need GPU acceleration

### Killed (DO NOT BUY MORE)
- R720/R710 — DDR3 chokes multi-instance LLM, power hog. Do not buy more. **But: already-owned DDR3 hardware is still valuable.** Use it for learning (Proxmox, LXC, replication practice). Run single Qwen instances per node. Flip the rest via DealsDesk.
- Tesla P40 — no Tensor Cores, no Flash Attention
- DDR5 used market — mostly scams, silent corruption risk
- Facebook Marketplace scraping — fully locked down
- Laptop RAM harvesting — mostly soldered LPDDR5

### LGA 2011 (X79) DDR3 ECC Multi-GPU Procurement — URGENT

**Context:** 4 LGA 2011 motherboards incoming. Each needs 64GB DDR3 ECC (4x16GB RDIMM). Dual or triple GPU per system.

**RAM Requirements:**
| Component | Qty per Board | Total Qty | Used Price Each | Total Cost |
|-----------|---------------|-----------|-----------------|------------|
| 16GB DDR3 ECC RDIMM | 4 | 16 | $20–$35 | ~$800–$1,400 |
| 32GB DDR3 ECC RDIMM | 2 | 4 | $40–$60 | ~$160–$240 |

**⚠️ URGENT — LGA 2011 DDR3 ECC RDIMM Sourcing:**
16x 16GB DDR3 ECC RDIMM needed immediately for 4 boards at 64GB each. eBay is the primary source at $20-35 each. Total ~$800-1,400 used. Do NOT delay — DDR3 ECC server RAM is increasingly scarce.

**⚠️ Pitfall — 32GB UDIMMs Blocked by CPU IMC:**
LGA 2011 X79 boards with E3-1200 v2/v3 CPUs have an IMC limit of 8Gb die density. 32GB UDIMMs (16Gb chips) will NOT POST. Maximum RAM per board is 64GB (4x16GB DDR3 ECC UDIMM). No BIOS workaround exists.

**4U Chassis for Dual/Triple GPU LGA 2011 Builds:**
| Chassis | GPU Support | PSU | Fans | Price | Notes |
|---------|-------------|-----|------|-------|-------|
| **OCG4660-4H12-C** | 4x dual-slot (335mm max) | User-provided | 3x 12038 hot-swappable | ~$350–$450 | Purpose-built GPU server |
| **Supermicro SC846** | Dual GPU optimized | 1200W/1000W redundant | Multiple 120mm | ~$400–$500 | Enterprise-grade, hot-swap PSU |
| **Chenbro RM42300** | ATX, 7 expansion slots | Rear mount, user-provided | 3x 120mm | ~$282 | Compact industrial, dust-proof filter |
| **InWin IW-RS424-07** | Dual-slot GPU | User-provided | Multiple | ~$300–$400 | GPU-optimized design |
| **OCTOSERVER 4U-E12G** | Up to 12 dual-slot or 6 triple-slot | User-provided | Push-pull dual array | ~$500–$700 | Most flexible, highest density |

**PSU Requirements for Dual/Triple GPU:**
| GPU Config | Min PSU | Recommended | Notes |
|------------|---------|-------------|-------|
| Dual GPU (2x RTX 3060) | 600W | 750W | ~300W total GPU draw |
| Dual GPU (2x RTX 4070) | 850W | 1000W | ~450W total GPU draw |
| Triple GPU (any) | 1000W | 1200W+ | ~600-900W total GPU draw |
| Triple + CPU | 1200W | 1500W | Add 150W for CPU + overhead |

**Fan Configuration for 4U Multi-GPU:**
| Configuration | Fans | Airflow | Best For |
|--------------|------|---------|----------|
| Standard | 3x 120mm | Front-to-back | Dual GPU |
| Enhanced | 6x 120mm | Front-to-back | Dual GPU, high wattage |
| Maximum | 8-12x 120mm | Push-pull | Triple GPU, sustained loads |

**⚠️ Pitfall — GPU Length in 4U Chassis:**
Before purchasing GPUs for a 4U chassis, verify the maximum GPU length supported. The OCG4660-4H12-C supports up to 335mm. Always check the chassis spec for GPU clearance before buying GPUs.

**⚠️ Pitfall — Proprietary PSU Mounts:**
Rackmount cases often use proprietary PSU mounts. Verify the PSU is compatible with the specific rackmount case's PSU interface (standard ATX PSU may need a mounting adapter).

**Recommendation:** OCG4660-4H12-C or Supermicro SC846 with 1200W 80+ Titanium PSU. 4 systems total ~$2,400-$3,600.

### Already-Owned Hardware Principle (CRITICAL)
**Use what you have. Learn on it. Replace when the replacement is proven.**
- DDR3 Xeons: single Qwen 2.5 7B per node runs fine. Proxmox with one purpose per VM. Flight simulator for skills that transfer to DDR4/DDR5.
- Never declare hardware "dead" if it's already paid for, running, and teaching you something.
- Phase-out only when the replacement node is live, tested, and stable for 7+ days.
- Brian corrected this absolutism. Do not repeat.

### DDR5 Reality (July 2026) — **CRITICAL: Specify Form Factor**

**Server DDR5 (ECC RDIMM) — AI/HPC demand tier:**
- 32GB RDIMM kit: $320-480 ($10-15/GB). 64GB RDIMM kit: $820-1,300 ($13-20/GB). 128GB 3DS RDIMM: $2,000-3,500+ ($16-27/GB).
- **No relief until 2028.** Current pricing is new baseline for server RAM.
- **HBM wafer allocation consuming advanced nodes:** SK Hynix ~60%, Samsung ~30%, Micron ~10% of leading-edge capacity redirected to HBM3/HBM3E.
- **Class-action lawsuit (June 2026):** Samsung/SK Hynix/Micron accused of coordinated DDR3/DDR4→HBM line conversion — artificial supply restriction.

**Workstation DDR5 (ECC UDIMM) — consumer/prosumer tier:**
- 16GB UDIMM: ~$85. 32GB UDIMM: ~$130-165. 64GB UDIMM: ~$250 (projected Q3).
- Significantly cheaper — different supply chain, lower demand from AI.

**Mini PC DDR5 (SODIMM/LPDDR5X) — integrated tier (Aug 2026):**
- Soldered LPDDR5X (EVO-X2, M900) or socketed SODIMM (M6 Ultra, F5A, K11/K12).
- **System-integrator arbitrage:** EVO-X2 at $3,499.99 with 128GB = $27.3/GB effective. M6 Ultra bare at $399 + DDR5 SODIMM = $3-5/GB. Beats component spot market ($12-27/GB for server RDIMM).
- **EVO-X1 at $1,149.99 with 32GB = $36.0/GB effective.** Not a memory arbitrage play — you're paying for the 890M GPU and Strix Point platform.
- **64GB DDR5 SODIMM kits now $800-$1,500 (Aug 2026 memory surge — up from $700-1,150 in Jul).** eBay inventory: 226 listings at $800-900, 381 at $1,000-1,500, 873 total (Aug 10, +12% in 48h — supply expanding, first sign of elasticity). Weighted avg $1,042 but primary cluster still at $850-950. Previously $300-400 in 2025. This makes building K11/K12 from barebones impossible. A fully built K11 with 64GB RAM now costs ~$1,234-$1,684 vs EVO-X1 at $1,149.99-$1,399.99 (all-in).
- **⚠️ DDR5 SODIMM supply expanding:** +95 listings in 48h (778→873). Primary cluster ($800-900) stable at 226. Upper cluster growing. First sign of supply elasticity since surge began. Monitor for price softening in primary cluster.
- **⚠️ NEVER quote DDR5 pricing without form factor.** See `references/ddr5-pricing-july2026.md` for details. See `references/ddr5-sodimm-pricing-2026.md` for SODIMM-specific pricing.
**⚠️ NEVER quote DDR5 pricing without form factor.** See `references/ddr5-pricing-july2026.md` for details.

**⚠️ Sep 2026 update: barebone+SODIMM model is BROKEN.** EVO-X1 pivot is the recommended strategy. See `references/procurement-analysis-sep11.md`.

---

### Memflation Hedge Strategy (Task 4 — July 18, 2026)

**Structural Reality:** AI/HBM has permanently captured >60% of leading-edge DRAM wafer capacity. This is not a cycle — it's a structural shift. TrendForce Q1 2026: conventional DRAM contract prices +90-95% QoQ, Server DRAM >+60% QoQ. Q2 2026 forecast: additional +58-63% QoQ.

**Supply-Side Evidence:**
- HBM uses 2.5-3× more wafer area per bit than DDR5 (TSV stacking + advanced packaging)
- Samsung/Micron/SK Hynix ending DDR4 production 2025-2026; DDR5-only roadmap
- CXMT (China) ramping: 300K wpm end-2026 → 420K wpm end-2027 → 500K wpm end-2028 — **but only qualified for DDR4/LPDDR4, not server DDR5 ECC RDIMM**
- New fab capacity (Samsung Taylor, Micron Idaho/Clay, SK Hynix Yongin) online late 2027-2028; by then AI demand 5-10× higher (HBM4, agentic AI)

**DDR4 EOL Pricing Inversion:** DDR4 8Gb die hit all-time high $20 (May 2026) — EOL scarcity premium. K11-Alpha's 192GB DDR4 on DDR3 platform (E5-2650 v2) is a depreciating asset.

**Procurement Imperative — FRONT-LOAD NOW:**
1. **Lock 96× 64GB DDR5-4800/5600 ECC RDIMM** for 4-node EPYC 9004 cluster (Task 2) at current $820-1,300/module — ~$100K memory BOM
2. **Liquidate K11-Alpha 192GB DDR4 (8×24GB)** on secondary market NOW at peak $15-25/GB — will collapse post-2028
3. **Hedge via EVO-X2/M6 Ultra:** Buy 4-8 units for 512GB-1TB DDR5 at $3-12/GB effective vs $12-27/GB component spot
4. **Negotiate 2027-2028 allocation agreements with price caps** using CSP commitment letters
5. **Budget 2.5× current DDR5 pricing** for 2027-2028 EPYC 9005/Intel Xeon 6 refresh cycle
6. **Monitor CXMT DDR5 RDIMM qualification** — if qualified by 2027, re-evaluate; baseline assumption: won't qualify

**Deliverable Format (JSON for deliberations):**
```json
{
  "position": "AGGRESSIVE FRONT-LOAD DDR5 PROCUREMENT NOW",
  "confidence": "92%",
  "bottleneck": "DDR5 server RDIMM allocation controlled by Samsung/Micron/SK Hynix — 16-24 week lead times, CSP-priority",
  "evidence": "TrendForce +90-95% QoQ Q1 2026; AMD/Micron/SKH guidance no relief until 2028; HBM wafer share 60/30/10; CXMT DDR5 RDIMM unqualified; class-action supply restriction allegations",
  "recommendation": "1. Place 96-module RDIMM allocation requests NOW. 2. Liquidate K11-Alpha DDR4 at peak. 3. Buy 4-8 EVO-X2/M6 Ultra as hedging vehicles. 4. Negotiate 2027-28 allocations with price caps. 5. Budget 2.5x for 2027-28 refresh."
}
```
See full deliberation at `/home/successbrian/deliberation_task4_memory_inflation_hedge.json`.

---

### DDR5 Server Platform Procurement: AMD EPYC 9004 (SP5) — July 2026

**Platform Overview:**
- **AMD EPYC 9004 Series (Genoa 9100-9600 up to 96C, Bergamo 9700 up to 128C)** — SP5 socket, 12-channel DDR5-4800 per socket, PCIe Gen5
- **Intel Xeon Scalable 4th/5th Gen (Sapphire/Emerald Rapids)** — LGA4677, 8-channel DDR5-4800, PCIe Gen5
- **Verdict:** EPYC 9004 preferred for inference — better core/$, 12-channel vs 8-channel memory bandwidth, Bergamo 128C density

**Target Platforms (2U Rackmount):**
| Platform | Sockets | DDR5 Slots | Max RAM | GPU Support | Best For |
|----------|---------|------------|---------|-------------|----------|
| Dell PowerEdge R7615 | 1 | 12 | 3TB | 6x DW GPU | Single-socket density, lower cost |
| Dell PowerEdge R7625 | 2 | 24 | 6TB | 6x DW GPU | **Primary target** — max core density, PCIe Gen5 x16 for 4-6 GPU |
| HPE ProLiant DL385 Gen11 | 2 | 24 | 6TB | 8x DW GPU | Alternative vendor, 36 SFF bays |

**Vendor References (July 2026):**
- **xByte Technologies** — Authorized Dell partner, recertified warranty. R7615/R7625 product pages with EPYC 9004 CPU pricing (e.g., EPYC 9554 64C @ $2,999 sale, 9634 84C, 9474F 48C)
- **ServerMonkey / TechMikeNY / NewServerLife** — Secondary refurbished sources, check eBay stores
- **eBay sold listings** — Primary price discovery for used market (search: "PowerEdge R7625 EPYC", "DL385 Gen11 EPYC")

**Procurement Decision Framework:**
1. **Workload dictates socket count:** 780M inference + 4-6 GPU attach → 2-socket (R7625/DL385) for PCIe Gen5 lane count
2. **CPU selection:** Bergamo 9754 (128C, 360W) or Genoa 9654 (96C, 360W) for max throughput; 9554 (64C, 360W) for value tier
3. **Memory config:** 512GB DDR5-4800 (8x64GB RDIMM) minimum for 2-socket; 12-channel/socket must be populated for full bandwidth
4. **Storage:** 8-12x NVMe U.2/U.3 bays for model cache + OS
5. **Budget targets (July 2026 estimates):**
   - R7625 2x 96C, 512GB DDR5, 8x 3.84TB NVMe: **$18-25K**
   - R7615 1x 96C, 256GB DDR5, 4x 3.84TB NVMe: **$12-15K**
   - DL385 Gen11 equivalent: **$20-28K**

**Database Tracking Gaps (Found July 2026):**
- `altair.hardware_price_history` — **does not exist** (need to create)
- `altair.hardware_targets` — **does not exist** (need to create)
- `public.component_catalog` — no DDR5/SP5/EPYC 9004 entries yet
- `public.marketplace_listings` / `altair.opportunity_mine` — no DDR5 server listings yet
- **Action:** Create tracking tables before next procurement cycle; populate with xByte/eBay pricing

**Deliberation Output Format (for infrastructure decisions):**
```json
{
  "position": "RECOMMEND [platform] as primary target, [alt] as secondary. Budget: $[range]. Timeline: [window].",
  "confidence": "XX%",
  "bottleneck": "[specific missing data blocking higher confidence]",
  "evidence": "[concise technical + market rationale]",
  "recommendation": "[numbered actionable steps with owners and deadlines]"
}
```
See Task 2 deliberation in `/home/successbrian/deliberations/tasks.json` for worked example.

---

### Worked Example: Task 2 — Next Server Acquisition (July 2026)

**Prompt:** "Next server acquisition - spec, budget, timeline for DDR5 platform to replace/supplement K11 fleet."

**Context:**
- K11-Alpha: Xeon E5-2650 v2, 192GB DDR3, PCIe 3.0, RTX 3060 12GB x4
- Workloads: LLM inference (llama.cpp, vLLM), training (Gemma 4 12B x30 retired), scraping, DB
- DDR5 platforms: AMD EPYC 9004 (Genoa/Bergamo, SP5, 12-ch DDR5-4800), Intel Xeon 4th/5th gen (Sapphire/Emerald Rapids, LGA4677, 8-ch DDR5-4800)
- PCIe 5.0 on both
- Budget: Hostinger KVM-4 VPS running ($X/mo), A2A hub candidate
- train_altair_brain RETIRED Jul 12 (freed ~80 CPU / ~17GB RAM on K11-Alpha)

**Deliberation Output:**
```json
{
  "position": "RECOMMEND R740XD at ~$899 as interim (DDR4, 2x 2699 v4, 256GB RAM, 8x NVMe). DEFER DDR5 (R7625/R7615 EPYC 9004 or DL385 Gen11) to Q1 2026 when EPYC 9005 'Turin' / Intel 6th gen 'Granite Rapids' launch stabilizes pricing. R740XD handles current inference + DB + scrapers; DDR5 node replaces K11-Alpha as GPU host.",
  "confidence": "75%",
  "bottleneck": "DDR5 RDIMM pricing floor ($320-480/32GB, $820-1,300/64GB) with no relief until 2028; EPYC 9004 platform at $18-25K for 2-socket 512GB config vs R740XD at $899 for comparable DDR4 throughput on current workloads.",
  "evidence": "R740XD 2x 2699 v4 (44C/88T) + 256GB DDR4 + 8x NVMe = $899 (eBay sold). EPYC 9654 96C + 512GB DDR5-4800 RDIMM = $820*16=$13,120 RAM alone. PCIe 5.0 GPU attach requires 2-socket for lane count. K11-Alpha is DDR3 — full replacement needed. train_altair_brain retirement frees K11 capacity for inference offload.",
  "recommendation": "1. Acquire R740XD at $899 (DealsDesk sourcing) — Week 1. 2. Migrate DB + scrapers to R740XD — Week 2. 3. Keep K11-Alpha as 780M inference head (RTX 3060 x4) — ongoing. 4. Deploy Hostinger KVM-4 as A2A hub — Week 1 ($5/mo). 5. Target DDR5 node procurement Q1 2026 (EPYC 9005 Turin launch window) — budget $20-25K. 6. When DDR5 node live: K11-Alpha → dedicated 780M inference; DDR5 node → GPU host (4-6x GPU via PCIe 5.0); R740XD → DB + orchestration."
}
```

**Key Learnings Captured:**
- **DDR4 sweet spot still exists**: R740XD at $899 delivers 44C/88T + 256GB DDR4 + 8x NVMe — sufficient for all non-GPU workloads today
- **DDR5 server RAM has no near-term relief**: RDIMM ECC pricing is AI/HPC demand tier; 2028 before normalization
- **Platform transition timing**: EPYC 9005 "Turin" (Zen 5, SP5) and Intel 6th gen "Granite Rapids" (LGA4700) launch H1 2026 — wait for gen-over-gen pricing pressure
- **K11-Alpha is DDR3, not DDR4:** K11-Alpha (Xeon E5-2650 v2) runs DDR3. The "DDR4 to DDR5 migration" premise is invalid for this node. Full node replacement required — no upgrade path. DDR3 nodes can run single Qwen 2.5 7B per node; repurpose as inference heads once DDR5 node is live.
- **Revenue-first gating**: DDR5 node purchase gated by KVM scraper revenue validation (see `references/revenue-first-hardware-procurement.md`)

**Key Pitfall — K11-Alpha is DDR3, not DDR4:**
K11-Alpha (Xeon E5-2650 v2) runs DDR3. The "DDR4 to DDR5 migration" premise is invalid for this node. Full node replacement required — no upgrade path. DDR3 nodes can run single Qwen 2.5 7B per node; repurpose as inference heads once DDR5 node is live.

## Gemini Prompt Pattern

Always include context about Brian's specific use case:
- "We run Qwen 2.5 7B workers, need hardware for distributed inference"
- "Home lab — power efficiency and noise matter"
- "Budget constrained — prioritize cost-effectiveness"
- "Ubuntu 24.04, Ollama, Python agents"

## User Preferences (CRITICAL)

- **Never assume what hardware is for.** Always ask Brian before assigning a use case. State only known facts (specs, source, price). Mark use cases as "TBD by Brian" until he defines them.
- **Real prices only.** Never estimate. If unsure, flag as "need research" for Idemia hours.
- **Verified purchases flagged** in database. Brian's actual purchases are the gold standard.
- **Tight answers.** No fluff. Numbers and actions.
- **Agent health is Lyra's job.** Brian sees money only in reports.

## GPU Selection Hierarchy (CRITICAL)

| Priority | GPU | Target Price | Notes |
|----------|-----|-------------|-------|
| 1 (preferred) | Radeon 780M | Under $380 barebone (K12 at $379.99 is current floor) | Best ML inference iGPU, 12 CUs, 2.8GHz |
| 2 (good) | Radeon 680M | — | 12 CUs (RDNA 2), 768 shaders — ~25% faster than 760M, older arch |
| 3 (acceptable) | Radeon 760M | Under $270 barebone (M6 Ultra at $269.99 is current floor) | 8 CUs (RDNA 3), 512 shaders — weaker GPU |
| 4 (never) | Radeon 660M | — | 6 CUs, insufficient for any ML workload |

**Rule:** GPU power: 780M > 680M > 760M > 660M. Never buy 660M (6 CU RDNA 2). 680M (12 CU RDNA 2) is ~25% faster than 760M (8 CU RDNA 3). 780M (12 CU RDNA 3) is the target.

**⚠️ PITFALL — Verify GPU with lspci, never assume from old specs:**
Hardware specs in documentation and session history may reference GPUs that were planned but never procured. Always run `lspci | grep -i vga` and `lspci | grep -i nvidia` on the actual machine before stating GPU capabilities. Do not trust database records or skill files — they may reflect aspirational specs, not reality. Aug 10, 2026: RTX 3060 referenced throughout ecosystem docs but never existed in the fleet.

## DDR5 Cost Constraint

DDR5 RAM is expensive and limits how many barebone machines can be acquired. The strategy is to buy more machines with less RAM each rather than fewer machines with more RAM.

**Two 64GB machines cost less than one 128GB machine**, and both can run Q6 models adequately. The cost constraint means we prioritize machine count over RAM per machine.

## Barebone Procurement Methodology (Jul 27, 2026 — UPDATED)

When evaluating a system that comes with RAM, NVMe, or other components, subtract the used market value of those components from the total price to determine the barebones cost.

**Example:**
- System: 780M with 32GB DDR5 + 1TB NVMe for $300
- Used 32GB DDR5 value: ~$140-175
- Used 1TB NVMe value: ~$35-45
- Barebones cost: $300 - $140-175 - $35-45 = $80-120
- Evaluation: $80-120 barebones < $275 target → ✅ Buy potential

**Component Value Reference (Used Market — Jul 2026 Verified):**

| Component | Used Market Value | Source |
|-----------|-------------------|--------|
| 16GB DDR5 SODIMM | ~$25-30 | eBay |
| 32GB DDR5 SODIMM | ~$140-175 | eBay (Jul 2026 surge) |
| 64GB DDR5 SODIMM kit (2x32GB) | ~$550-650 | eBay (2026 memory surge) |
| 128GB DDR5 (2x64GB) | ~$1,349.99 new | Crucial CT2K64G56C46S5 |
| 1TB NVMe SSD | ~$35-45 | eBay |
| 2TB NVMe SSD | ~$60-75 | eBay |
| 4TB NVMe SSD | ~$100-120 | eBay |

**⚠️ DDR5 SODIMM pricing surge (Jul 2026):** 64GB kits are ~$550-650 used, not ~$90-110. The 2026 AI memory demand has driven DDR5 SODIMM prices up 5-6x. Always verify current pricing before calculating barebones cost. See `references/ddr5-sodimm-pricing-2026.md` for details.

**⚠️ 128GB DDR5 SODIMM is $1,349.99 new with virtually no used market.** This makes EVO-X1 (which includes 128GB unified memory) a stronger value proposition than building from barebones + SODIMMs.

**⚠️ Pitfall — Do Not Confuse User Uncertainty with Exclusion:**
When the user says "likely not the GMKtec K11" or "probably not X," they are expressing uncertainty, NOT making a decision to exclude. Do not treat tentative language as a definitive constraint. Ask for clarification before removing options from consideration.

**Deal Evaluation Process:**
1. Find system listing with 780M or 760M
2. Check for OCuLink and dual 2.5GbE
3. Note total price and included components
4. Subtract used value of RAM, NVMe, WiFi card, etc.
5. Compare barebones cost to target price
6. If within budget and meets all criteria → evaluate for purchase

### SC846 vs OCG4660 Chassis Decision (Jul 27, 2026)

| Scenario | Recommended Chassis | Why |
|----------|---------------------|-----|
| Dual GPU (2 GPUs per system) | **Supermicro SC846** | PSU included, 24x drive bays, enterprise-grade |
| Triple+ GPU (3+ GPUs per system) | **OCG4660-4H12-C** | 11x PCIe slots, purpose-built multi-GPU cooling |

**SC846 for LGA 2011 builds:** 4U rackmount, dual redundant Platinum PSU (1200W), 24x 3.5" drive bays, ~$400-500 used/refurb incl. PSU and rails. Best value for dual-GPU configurations.

**OCG4660-4H12-C for multi-GPU density:** 4x dual-slot GPUs (335mm max), 11x PCIe slots, CRPS redundant PSU support (1300W-2700W+), ~$350-450. Best for 3+ GPU configurations.

### LGA 2011 DDR3 ECC Procurement — URGENT

**Context:** 4 LGA 2011 motherboards incoming. Each needs 64GB DDR3 ECC (4x16GB RDIMM). Dual or triple GPU per system.

**RAM Requirements:**
| Component | Qty per Board | Total Qty | Used Price Each | Total Cost |
|-----------|---------------|-----------|-----------------|------------|
| 16GB DDR3 ECC RDIMM | 4 | 16 | $20-35 | ~$800-1,400 |

**⚠️ URGENT — LGA 2011 DDR3 ECC RDIMM Sourcing:**
16x 16GB DDR3 ECC RDIMM needed immediately for 4 boards at 64GB each. eBay is the primary source at $20-35 each. Total ~$800-1,400 used. Do NOT delay — DDR3 ECC server RAM is increasingly scarce.

**⚠️ Pitfall — 32GB UDIMMs Blocked by CPU IMC:**
LGA 2011 X79 boards with E3-1200 v2/v3 CPUs have an IMC limit of 8Gb die density. 32GB UDIMMs (16Gb chips) will NOT POST. Maximum RAM per board is 64GB (4x16GB DDR3 ECC UDIMM). No BIOS workaround exists.

**4U Chassis for LGA 2011 Dual-GPU Builds:**
- **Supermicro SC846** ✅ DECIDED for 4 systems — dual redundant Platinum PSU included, 24x drive bays, ~$400-500 used/refurb
- **OCG4660-4H12-C** — alternative for 3+ GPU configs, ~$350-450

**4 Systems Total Cost (SC846):**
- Chassis: 4x ~$400-500 = ~$1,600-2,000 (incl. PSU)
- RAM: 16x 16GB DDR3 ECC RDIMM = ~$800-1,400
- Fans: 4x sets = ~$200-400
- **Total: ~$2,600-3,800**

### GPU Selection Hierarchy (CRITICAL)

| Priority | GPU | Target Price | Notes |
|----------|-----|-------------|-------|
| 1 (preferred) | Radeon 780M | Under $380 barebone (K12 at $379.99 is current floor) | Best ML inference iGPU, 12 CUs, 2.8GHz |
| 2 (good) | Radeon 680M | — | 12 CUs (RDNA 2), 768 shaders — ~25% faster than 760M, older arch |
| 3 (acceptable) | Radeon 760M | Under $270 barebone (M6 Ultra at $269.99 is current floor) | 8 CUs (RDNA 3), 512 shaders — weaker GPU |
| 4 (never) | Radeon 660M | — | 6 CUs, insufficient for any ML workload |

**Rule:** GPU power: 780M > 680M > 760M > 660M. Never buy 660M (6 CU RDNA 2). 680M (12 CU RDNA 2) is ~25% faster than 760M (8 CU RDNA 3). 780M (12 CU RDNA 3) is the target.

**⚠️ PITFALL — Verify GPU with lspci, never assume from old specs:**
Aug 10, 2026: RTX 3060 referenced throughout ecosystem docs but never existed in the fleet. Always verify with `lspci` on the actual hardware.

**⚠️ Pitfall — Do Not Confuse User Uncertainty with Exclusion:**
When the user says "likely not the GMKtec K11" or "probably not X," they are expressing uncertainty, NOT making a decision to exclude. Do not treat tentative language as a definitive constraint. Ask for clarification before removing options from consideration.
5. Compare barebones cost to target price
6. If within budget and meets all criteria → evaluate for purchase

## EVO-X1 vs K12 Pre-Configured: Price Parity Showdown (Aug 2026)

**Critical finding:** Both are exactly **$1,149.99** on gmktec.com.

| Metric | EVO-X1 32GB/1TB | K12 64GB+1TB |
|--------|-----------------|--------------|
| Price | **$1,149.99** | **$1,149.99** |
| GPU | Radeon 890M (16 CU, RDNA 3.5) | Radeon 780M (12 CU, RDNA 3) |
| CPU | Ryzen AI 9 HX 370 (Strix Point) | Ryzen 7 H255 (Hawk Point) |
| RAM | 32GB LPDDR5X (soldered) | 64GB DDR5 (socketed, upgradable to 128GB) |
| Storage | 1TB NVMe | 1TB NVMe |
| RAM upgradable | ❌ Soldered | ✅ 2x SODIMM slots |
| GPU advantage | **+33% more CUs** | Baseline |

**Verdict:** For the same price, EVO-X1 wins on compute (better GPU + CPU). K12 wins on RAM capacity (upgradable to 128GB). Choose EVO-X1 for GPU inference, K12 64GB for CPU inference workloads needing >32GB.

### Finalized Agent-Node Topology (Aug 25, 2026)

**Decision principle: Inference nodes and agent nodes are SEPARATE. No agents run on inference nodes.**

| Tier | Nodes | Role | Workloads |
|------|-------|------|-----------|
| **Control Plane + Workers + DB** | **DL380-1**, **DL380-2** | Agent hosting | altair (orchestrator, A2A hub), meghan-alpha, vera, oliabo-edina, gotbackup, trafficstreemz, PostgreSQL primary/replica |
| **Gateway** | **Precision 3620** | dealsdesk ONLY | dealsdesk (scraping, eBay, Telegram, pricing, alerts) |
| **Cognitive Inference** | **K11-Alpha**, **K11-Bravo**, **F2** | Ollama (primary) | qwen2.5:14b, gemma4:12b, glm4:9b — meghan, dealsdesk cognitive calls |
| **Penny Inference** | **Aoostar #1**, **Aoostar #2** | Ollama (edge) | qwen2.5:7b ×4 total (penny:latest) — grunt workers via A2A |
| **Reserve Pool** | 15+ nodes (z240, asus-prime, optiplex, hp-prodesk, acer, custom, node-echo, m700-tiny) | Unassigned | Scraper/enrichment pool, backup, expansion |

**Routing:**
- Agents on DL380 → A2A → Inference nodes (K11/F2 for cognitive, Aoostars for penny)
- dealsdesk (Precision 3620) → A2A → K11/F2 for cognitive pricing
- penny workers distributed across Aoostar #1/#2 (2 each)
- K11-Alpha/Bravo: inference ONLY, no agents
- Aoostars: inference ONLY, no agents
- F2: inference ONLY, no agents

**Network:**
- Tailscale mesh between all nodes
- A2A hub on DL380-1 (port 18087)
- PostgreSQL on DL380-1 (primary) + DL380-2 (replica)
- Ollama APIs: K11/F2 on :11434, Aoostars on :11434 (Tailscale IPs)

**Missing/To-Do:**
- DL380-1/2: Install Ubuntu, PostgreSQL HA, A2A hub, migrate agents
- Precision 3620: Deploy dealsdesk gateway (OS, Hermes, systemd, A2A register)
- Aoostar #1/2: OS + Ollama + Tailscale + penny:latest + qwen2.5:7b
- K11-Bravo: Provision Ollama + models (currently idle)
- Reserve nodes: Assign to scraper/enrichment pools or document as spare

See `references/agent-node-architecture-aug25-2026.md` for full decision record.

### DealsDesk Procurement Workflow (Jul 27, 2026)

When passing buying strategies to DealsDesk for analysis:

1. **Document the criteria** — GPU, ports, RAM capacity, price targets
2. **Define the barebone cost methodology** — total price minus RAM/NVMe value
3. **Set daily analysis cadence** — DealsDesk checks pricing at 9am daily
4. **Track price history** — record every price check with vendor, date, on_sale flag
5. **Flag buy potential** — when barebones cost < target price and all criteria met
6. **Compare scenarios** — EVO-X1 vs SODIMM machines, wave-based buying

**DealsDesk Daily Analysis Tasks:**
1. Browser-navigate to gmktec.com/collections/mini-pc for live pricing + price-increase banner status
2. Browser-navigate to ebay.com/sch for DDR5 SODIMM pricing — read the sidebar inventory graph for price distribution (no scraping needed)
3. Update `dealsdesk.price_reference` with all live prices (source-tagged, dated)
4. Run scenario calculators for each procurement wave
5. Track price history and identify best buying windows
6. Report buy/no-buy recommendations with barebone cost calculations

**⚠️ PITFALL — web_search is useless for eBay/Amazon hardware pricing:**
`web_search` returns site index pages (ebay.com, amazon.com homepages), not product listings. Never rely on web_search for eBay/Amazon/Newegg pricing. Always use browser navigation directly to search result pages (ebay.com/sch, amazon.com/s). The eBay sidebar inventory graph (price-range histogram in the filter panel) gives price distribution data without needing to scrape individual listings — read it from the browser snapshot.

### Gemini RAM Pricing Prompt Pattern (Jul 27, 2026)

When asking Gemini for RAM pricing details, use this structured prompt pattern:

1. **Specify exact configurations** — 32GB/64GB/128GB DDR5 SODIMM, DDR4 DIMM, DDR3 SODIMM
2. **Request both new and used prices** — eBay, Amazon, Newegg, Crucial, Kingston, Corsair
3. **Ask for price trends** — 30-day changes, 3-month trends
4. **Request source attribution** — specific prices with sources and dates
5. **Flag anomalies** — anything that looks like a good deal or price spike
6. **Ask about upcoming deals** — flash sales, back-to-school promotions, new product launches that might affect pricing

**Key DDR5 SODIMM Pricing (Aug 2026 Verified):**
- 32GB DDR5 SODIMM: $210 new, $140-175 used (773 listings, healthy market)
- 64GB DDR5 SODIMM kit (2x32GB): $800-1,500 new (226 at $800-900, 381 at $1,000-1,500, 873 total Aug 10). $550-650 used (drying up — only 43 used listings, 4.9% of total)
- 128GB DDR5 SODIMM (2x64GB): $1,349.99 new (Crucial), virtually no used market
- 16GB DDR5 SODIMM: $110-135 new, $70-90 used

**⚠️ DDR5 SODIMM supply expanding:** +95 listings in 48h (778→873 Aug 8→10). First sign of supply elasticity. Primary cluster ($800-900) stable. Monitor for softening.

**Key DDR4/DDR3 Pricing (Jul 2026 Verified):**
- 16GB DDR4 DIMM: $30-45 used, $60-80 new
- 32GB DDR4 DIMM (2x16GB): $80-120 used, $150-180 new
- 32GB DDR4 SODIMM (2x16GB): $110-140 used, $180-195 new
- 16GB DDR4 SODIMM: $45-60 used
- 8GB DDR3 SODIMM: $12-20 used
- 4GB DDR3 DIMM: $5-10 used

**Key Insight:** DDR5 prices have more than doubled compared to early 2025 baselines. Enterprise AI memory hoarding continues to suppress consumer discounts. Prices are stuck at elevated highs through May-July 2026. Buy DDR4 for existing systems (cheap used, plentiful supply). Buy DDR5 only for new machines that require it.

## Hardware Procurement Workflow (CRITICAL)

**Role Separation:**
- **DealsDesk** handles procurement and compute acquisition. When GPU or hardware is needed, DealsDesk creates build requests and procurement orders.
- **Altair + Brian** discuss what is acceptable or not. The acceptability, orchestration, and getting real work done falls on Altair and Brian working as a team.
- **Altair never assumes hardware exists.** State requirements and let DealsDesk handle procurement.

**GPU Procurement Approach:**
- **Focus on what's needed, not what's owned.** When discussing GPU requirements, do not reference existing inventory. State the VRAM, interface, and use case needed.
- **Minimum 12GB VRAM.** Never suggest 8GB GPUs. The ecosystem standard is 12GB minimum.
- **PCIe generation matching:** PCIe 3.0 slots need PCIe 3.0 GPUs (or PCIe 4.0 GPUs which are backward compatible). PCIe 4.0 slots (EPYC 7xx3) need PCIe 4.0 GPUs.
- **RTX 3060 12GB** is the baseline GPU for Node Echo (X11SSL-F, PCIe 3.0). It's the right fit for Penny batch extraction.
- **EPYC 7xx3 builds** use PCIe 4.0 and procure GPUs on demand when requested. They are not pre-allocated.

**Penny Workload Pattern:**
- Penny (Qwen 2.5 7B Q6) runs batch extraction: prompt/clear/prompt/clear
- One instance per RTX 3060 12GB
- KV cache clears between runs — no long chat context
- Batch mode means predictable, bounded VRAM usage (~7-8.5GB per run)

**Pitfall — Don't Reference Existing Inventory When Discussing Future Needs:**
When the user asks about GPU needs for a workload, do NOT list what GPUs already exist in inventory. Focus on what's needed for the workload and what needs to be procured. The user explicitly corrected this: "you don't worry about what we have. you worry about what we need."

## Hardware Analysis Workflow

When user mentions a hardware listing:
1. **Check `ecosystem_central.public.marketplace_listings`** for comparable configs
2. **Extract key specs** and map to tracked models (cores, RAM, storage type)
3. **Calculate spread** against market_value using TWMA formula
4. **Insert to `opportunity_mine`** with estimated_value (TEXT field, not numeric), urgency, status='pending_brian'
5. **Verify SSD/NVMe type** for accurate valuation (SATA vs NVMe = 3x value difference)

### Database Schema Pitfall
- `opportunity_mine.estimated_value` is a TEXT field, not numeric - format as '$1200-1500' or '1200 to 1500'
- `marketplace_listings.price` and `market_value` are NUMERIC(10,2) - use numeric values

### Server Valuation Rules
- **R730XD/R740XD**: NVMe drives add $200-400 premium; SATA SSDs are baseline
- **CPU count matters**: 40-core (Gold 6148) vs 24-core (Gold 5220) affects 20-30% of value
- **RAM pricing**: 128GB DDR4 servers add $200-400 vs 64GB configs
- **Seller reliability**: >99% positive + 5+ items sold = trust for larger purchases

### Server Generation Quick-Compare (HPE ProLiant)

When evaluating HPE servers across generations, use this reference. Full analysis in `references/gen10-value-analysis-aug12-2026.md`.

| Factor | Gen8 (DL380p) | Gen9 | Gen10 |
|--------|--------------|------|-------|
| Typical price (bare) | $40-50 | $150-200 | $440+ |
| RAM gen | DDR3 ECC | DDR4-2400 | DDR4-2666 |
| RAM cost per 32GB | $7-9 | $25-35 | $35-45 |
| CPU arch | Ivy Bridge (22nm, 2013) | Haswell/Broadwell | Skylake-SP (14nm) |
| PCIe | 3.0 | 3.0 | 3.0 |
| NVMe native | No | No | Yes (U.2 bays) |
| AVX-512 | No | No | Yes |

**Verdict**: Gen10 is a BUY only when the RAM arbitrage works (loaded server where DDR4 alone exceeds asking price, e.g., 256GB DDR4 in a $426 server). For scraper/worker nodes, Gen8 at $40-50 is unbeatable. For DB servers, Gen10's NVMe + DDR4 bandwidth justify the premium. Always check `public.marketplace_listings` for current listings before quoting prices — listings age out fast.

### July 2026 Pattern: Hardware Opportunity Assessment

When user mentions a specific listing:
1. **Check `ecosystem_central.public.marketplace_listings`** for comparable configs + pricing
2. **Extract key specs**: cores, RAM, storage type (SATA vs NVMe critical)
3. **Calculate spread**: market_value - price, prioritize completeness
4. **Insert to `opportunity_mine`** with TEXT estimated_value field
5. **Document in memory**: Create daily file for future reference

### Android Emulation Hardware (Waydroid / Redroid)

**When:** Planning a dedicated machine for running multiple Android emulator instances — mobile app testing, automation, mobile lead enrichment, or mobile workload isolation.

**Key distinction from LLM inference hardware:**
- Waydroid can run headless with software rendering (no GPU needed)
- Redroid requires GPU passthrough for usable performance
- USB video chip is a cost-effective alternative for headless display output
- Android emulation is CPU + RAM intensive, not GPU intensive (for headless Waydroid)

**Coral TPU USB — NOT for Android emulation.** The Google Coral TPU USB is deployed on Node Echo (X11SSL-F) for Frigate camera person detection (front door, garage, etc.). It is a TensorFlow Lite ML accelerator, not a GPU. It does NOT provide GPU acceleration for Android emulators. Do not confuse the Coral TPU with a GPU for emulation purposes.

**Hardware sizing for 4-8+ concurrent instances:**
| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 8 cores | 16+ cores |
| RAM | 32 GB | 64-128 GB |
| GPU | None (Waydroid headless) | 1-2 GPUs (Redroid/interactive) |
| Storage | 100 GB | 200+ GB NVMe |

**Machine separation rule:** Android emulation must run on a separate machine from Node Echo (X11SSL-F). The X11SSL-F's remaining pool (3 CPU threads, ~45 GB RAM) is shared across Penny, host services, and agents. Android emulators would starve the entire ecosystem.

**Cost-effective entry points:**
1. Used Dell PowerEdge / HP ProLiant — 64-128 GB RAM, 8-16 cores, add GPU ($300-600 server + $300-400 GPU)
2. Custom build on used Xeon W-series board — 128 GB RAM, 16-24 cores, 2x GPU ($800-1200)
3. USB video chip only — no GPU needed for headless Waydroid ($30-80 per chip)

See `references/android-emulation-hardware.md` in the `hardware-deployment-patterns` skill for detailed specs.

### KVM Slice Procurement Pattern
For disposable scraper workloads, use cheap KVM VPS instead of buying hardware:
- **Pricing:** $1-3/mo for geo-diverse disposable instances
- **Use case:** Scrapers, temporary workloads, overflow compute
- **Pattern:** 5x KVM slices = $15/mo vs $200+ for dedicated server
- **Advantage:** Easy to recreate when accounts get banned
- **Vendor options:** Hostinger KVM-4 ($5/mo with $20 credit), various alternatives

### DGX Spark Assessment Pattern

When high-end GPU becomes target of opportunity:
1. **Revenue threshold required** - Do not pursue until KVM scrapers prove lead conversion
2. **Document opportunity** - Insert to `opportunity_mine` with urgency based on availability
3. **Calculate payback** - Months to recoup = price / (signups needed to justify upgrade)
4. **Time sensitivity** - Flag "limited units available" in description
5. **DGX Spark example** - $4,500 with 6 units available, wait for 6 signups to validate

### Revenue-First Procurement Sequence

Before any hardware purchase >$500:
1. Deploy cheap KVM scrapers ($10-15/mo) to prove lead quality
2. Get 3-5 signups to validate the model works
3. Calculate actual revenue per month from leads
4. Use real revenue numbers to justify next purchase
5. Document ROI path in opportunity_mine

**Example flow:** KVM ($10) → 30 signups ($750) → DGX Spark ($4,500) after 6 signups
- Each validated signup = $25 upfront + residuals
- Six signups = $150 paid, $4,350 remaining = proven case for DGX Spark