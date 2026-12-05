---
name: dealsdesk-intelligence
description: "DealsDesk MRP/ERP intelligence — budget-constrained purchasing, phased fleet planning, board lifecycle management, memory intelligence, specialized node types, and Gemini pricing fallback. Extends dealsdesk-ecosystem with the purchasing brain."
version: 1.0.0
author: Altair / SuccessBrianOS
tags: [dealsdesk, mrp, erp, procurement, planning, lifecycle, memory, nodes]
related_skills: [dealsdesk-ecosystem, gemini-pricing-fallback, gpu-vram-requirements, infrastructure-planning]
---

# DealsDesk Intelligence

The purchasing brain for the SBOS fleet. DealsDesk has the data (what we have, what it costs, whether it fits). Altair has the intent (what to build, why, what it runs). Together they make intelligent purchasing decisions with limited budget.

## Trigger
Use when: making purchasing decisions with limited budget, comparing build options, planning fleet expansion, managing board lifecycle, determining what to buy next.

## Core Principle
**Never guess prices. Every price discussion starts from verified data. When data is unavailable, use the Gemini pricing fallback.**

## Phased Purchasing Planner

Every purchase order is evaluated against a phased plan. Each phase unlocks a new capability tier:

| Phase | Buy | Cost | Capability Unlocked |
|-------|-----|------|---------------------|
| 0 | Current inventory | $0 | Penny extraction node |
| 1 | 1x M40 | ~$145 | Morpheus intelligence (8-12 t/s) |
| 2 | 2x M40 | ~$290 | Gemma4-31B FP16 32K (1-3 t/s) |
| 3 | 2x M40 + DDR3 | ~$330 | Gemma4-31B FP16 128K (1-3 t/s) |
| 4 | 2x M40 | ~$300 | Full fleet redundancy |

**Next best buy algorithm:** Given current inventory + budget remaining, recommend the purchase that maximizes capability gain per dollar.

## Build Comparison Matrix

DealsDesk compares build options head-to-head:

| Platform | Board + CPU Cost | PCIe Lanes | Best For |
|----------|:---:|:---:|---------|
| EPYC 7xx2 (H11SSL-i) | ~$525 | 128 | High-density GPU nodes |
| Xeon 6248R (X11DAi-N) | ~$850-900 | 80+ | Dual-socket workloads |
| X9/X10 (budget) | ~$220-250 | PCIe Gen 3 | Fastest path to working fleet |

**EPYC 7xx2 wins** on cost per PCIe lane and single-CPU simplicity. X9/X10 is the fastest path with existing inventory.

## Board Lifecycle Management

When a board is pulled from active deployment and replaced with a newer model, DealsDesk triggers a cascade:

### Swap Triggers (7-step cascade)

| Step | Action | Priority |
|------|--------|:---:|
| 1 | Detach all GPU assignments | 🔴 |
| 2 | Deallocate all model deployments from that board | 🔴 |
| 3 | Migrate running models to other active boards | 🔴 |
| 4 | Match the board's CPUs to available inventory | 🟡 |
| 5 | Check DealsDesk for CPU availability listings | 🟡 |
| 6 | Propose rebuild options (X79→new build, EPYC, other ecosystem) | 🟢 |
| 7 | If no rebuild match: flag for sale/repurpose | 🟢 |

### Repurposing Options

When a pulled board has no rebuild path:

| Option | Condition | Action |
|--------|-----------|--------|
| Rebuild as X79 | Spare CPUs + compatible board | Swap into new X79 build |
| Rebuild as EPYC | EPYC 7xx2 + SP3 board | Remove old CPU, install EPYC |
| Rebuild as Xeon 6248R | LGA 3647 board available | Remove old CPU, install 6248R |
| Sell as-is on eBay | No compatible parts available | List on eBay, recover cost |
| Sell CPUs separately | Board not worth selling alone | List CPUs individually |
| Donate to ecosystem | Another agent needs parts | Transfer via A2A |
| Spare parts | Components still functional | Store for future builds |

### Daily MRP/ERP Re-Run Cycle

DealsDesk re-runs the full MRP/ERP cycle daily:

1. **Inventory check** — what's in hand, pending, deployed
2. **Price check** — current market prices for all tracked components
3. **Gap analysis** — what's missing from desired fleet state
4. **Budget check** — remaining funds, phased purchase plan
5. **Board lifecycle** — any boards pending swap? Trigger cascade
6. **CPU matching** — any pulled CPUs with no rebuild path? Flag for sale
7. **Purchase recommendation** — next best buy given current state
8. **Fleet optimization** — recalculate model-to-GPU allocation
9. **Report** — deliver daily summary to Altair

## Memory Intelligence

DealsDesk tracks memory configurations for high-RAM nodes:

| Memory Type | Capacity | Use Case | Notes |
|-------------|----------|----------|-------|
| Standard DDR4 ECC | 64-128GB | General inference | Baseline for most nodes |
| LRDIMM 64GB | 256-512GB | Database nodes | Load-reduced, 4x density per slot |
| 3D-stacked RAM | 512GB-1TB+ | Multi-agent nodes | Maximum bandwidth, massive-RAM workloads |
| GPU-optimized | 64-128GB | Inference nodes | Matched to GPU VRAM for model loading |

### RAM Profile Decision Tree

```
Does the node need >128GB RAM?
  → Yes: LRDIMM 64GB or 3D-stacked
  → No: Standard DDR4 ECC

Is the node GPU-heavy (inference)?
  → Yes: GPU-optimized profile (match VRAM to model requirements)
  → No: Standard DDR4 ECC or LRDIMM

Is the node a database node?
  → Yes: LRDIMM 64GB (maximize RAM for caching)
  → No: Standard DDR4 ECC
```

## Specialized Node Types

DealsDesk tracks 8 specialized node profiles, each with CPU/RAM/GPU/Storage/Network specs matched to purpose:

| Node Type | CPU | RAM | GPU | Storage | Network | Purpose |
|-----------|-----|-----|-----|---------|---------|---------|
| Inference | Any | 64-128GB | 2-4x M40 | NVMe+SSD | 1GbE | Model inference |
| Database | EPYC | 256GB+ | None | NVMe+HDD | 10GbE | Massive DB caching |
| Agent | Xeon | 64-128GB | None | NVMe | 1GbE | Running Hermes agents |
| Multi-Agent | EPYC | 128-256GB | 1-2x GPU | NVMe | 10GbE | Agent coordination |
| Application | Xeon | 64GB | None | NVMe | 2.5GbE | Web serving, APIs |
| Intelligence | EPYC | 128GB+ | 2-4x M40 | NVMe | 10GbE | Deep reasoning (Gemma4-31B) |
| Extraction | Xeon | 64GB | 1-2x GPU | NVMe | 1GbE | Batch data extraction |
| Spare/Failover | Any | 32-64GB | 1x GPU | SSD | 1GbE | Hot standby |

## Gemini Pricing Fallback

When eBay/API pricing data is unavailable, DealsDesk generates a Gemini prompt for live search. See the `gemini-pricing-fallback` skill for the prompt template and usage pattern.

**Key Gemini prompt pattern:**
```
Search eBay sold listings for [component]. Filter: used, working, buy-it-now, last 30 days.
Return: median sold price, price range, brand breakdown, red flags. Format: compact table.
```

## Feedback Loop

```
Daily MRP/ERP Run:
  Inventory → Pricing → Gap Analysis → Budget Check → Board Lifecycle → CPU Matching → Recommendation
                                                                                                    ↓
                                                                                              Altair Review
                                                                                                    ↓
                                                                                          Approve / Adjust
                                                                                                    ↓
                                                                                   Purchase Order Created
                                                                                                    ↓
                                                                                   Inventory Updated
                                                                                                    ↓
                                                                                   Triggers Fire
                                                                                                    ↓
                                                                               Compatibility Check
                                                                                                    ↓
                                                                               Fleet Recalculation
                                                                                                    ↓
                                                                               Next Day's Run
```

## Key Pitfalls

- **Never assume what hardware is for** — always ask Brian before assigning a use case. State only known facts (specs, source, price). Mark use cases as "TBD by Brian" until he defines them.
- **Never guess prices** — if data is unavailable, use Gemini fallback or flag as "need research"
- **Board swaps cascade** — pulling a board from active deployment triggers GPU detachment, model migration, CPU matching, and rebuild/sale proposals. Don't skip the cascade.
- **LRDIMM vs standard DDR4** — LRDIMM 64GB is for database nodes and multi-agent nodes that need >128GB. Standard DDR4 ECC is sufficient for inference and extraction nodes.
- **EPYC vs X9/X10** — EPYC wins on PCIe density and capability per dollar. X9/X10 wins on speed to deployment with existing inventory. Choose based on budget and timeline.
- **BOM completeness** — Always include chassis, PSU, cooling shrouds, and power adapters in BOM calculations. Missing any of these causes real cost overruns. M40s need 8-pin EPS power cables (not PCIe) and passive cooling shrouds with blowers. X79 boards need E-ATX chassis with adequate airflow for dual 250W GPUs.
- **Model spec verification** — Always verify model context window specs from primary sources (Wikipedia, HuggingFace model card). Don't rely on memory — the Gemma 4 31B context window was misremembered as 32K (that was Gemma 3) when it's actually 128K-256K for Gemma 4. Wrong specs lead to wrong VRAM calculations.
- **Quantization precision** — Be precise about quantization types (FP16, Q8, Q6, Q4). They have vastly different VRAM and speed implications. FP16 doubles VRAM vs Q8. Mixing them up in deployment planning causes out-of-memory failures or underutilized hardware.
- **Follow user's build priority** — When the user says "we're moving forward with X79 board builds," don't override with your own recommendation. The user's priority is the starting point. Your job is to support it with data, not redirect it.

## Reference Files

- `references/dealsdesk-user-requirements.md` — full user requirements spec from Altair
- `references/dealsdesk-intelligence-spec.md` — detailed intelligence spec including pricing, fleet planning, and board lifecycle

## Related Skills

- `dealsdesk-ecosystem` — core DealsDesk system (grading engine, hardware price tracking, deal alerting)
- `gemini-pricing-fallback` — prompt template for live pricing when eBay data unavailable
- `gpu-vram-requirements` — VRAM requirements for all official SBOS models
- `infrastructure-planning` — hardware procurement research methodology
- `hardware-deployment-patterns` — X79, EPYC, and rack deployment patterns