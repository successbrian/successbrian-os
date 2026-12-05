# Fleet Planning Engine — Phased Purchasing with Limited Budget

> Generated 2026-07-30 from Altair's session with Brian.
> Part of dealsdesk-ecosystem skill.

## Core Principle

Every purchase should unlock a new capability tier. Don't buy components that don't immediately enable a new model or workload.

## Phased Build Planner

| Phase | Buy | Cost | Unlocks | Cumulative Capability |
|-------|-----|------|---------|----------------------|
| **0** | Already have | $0 | 1 M40 → Penny (15-20 t/s) | Extraction node |
| **1** | 1x M40 | ~$145 | 2 M40s → Morpheus (8-12 t/s) | Intelligence node |
| **2** | 2x M40 | ~$290 | 4 M40s → Gemma4-31B FP16 32K (1-3 t/s) | Deep reasoning node |
| **3** | 2x M40 | ~$290 | 6 M40s → 31B 128K + redundancy | Fleet expansion |
| **4** | 2x M40 | ~$290 | 8 M40s → full fleet | 256K context, parallel models |

## Build Options Comparison

| Option | CPUs | Motherboard | GPUs/Board | Key Advantage | Key Risk |
|--------|------|-------------|:---:|---------------|----------|
| **A: Supermicro X9/X10** | 8 remaining E5-2650 v2 | Supermicro LGA 2011, 4x PCIe x16 | 4 | Same CPUs, 2x GPU density | X9/X10 boards aging, harder to source |
| **B: EPYC 7xx2** | 8 EPYC 7xx2 ($45 each) | New SP3 boards, DDR4 | 4+ | PCIe 4.0, more cores, modern platform | New motherboard cost, DDR4 RAM needed |
| **C: Xeon Gold 6248R** | 20 available ($200/each) | LGA 3647 boards | 4+ | We have 20, $4000 lot already bought | Need LGA 3647 boards, different socket |
| **D: Hybrid** | Mix platforms | Mixed | Mixed | Best of both worlds | Two motherboard types to manage |

## Decision Criteria (ranked)
1. Cost per GPU — lowest $/GPU wins
2. Capability per dollar — what models can each node run?
3. Time to deploy — what's already in inventory vs. what needs sourcing?
4. Platform longevity — supportable in 2 years?
5. Budget fit — does it fit within remaining funds?

## Compatibility Engine

Before any purchase, validate the build:
- Socket compatibility (CPU ↔ motherboard)
- RAM type (DDR3 vs DDR4, ECC vs non-ECC, slot count)
- GPU power (PSU wattage + PCIe power connectors vs GPU TDP)
- GPU physical fit (board has enough x16 slots for GPU count)
- GPU power cables (M40 needs 8-pin EPS, not PCIe)
- Storage interface (M.2 slot available? SATA ports available?)
- Chassis compatibility (board form factor in chassis)
- Thermal (dual 250W GPUs need adequate airflow)
- PCIe generation (GPU at x8 vs x16, gen3 vs gen4)

## Cross-Platform Compatibility

When mixing platforms (e.g., X79 + Supermicro):
- Different RAM types (DDR3 vs DDR4) — can't share RAM
- Different CPU sockets — can't share CPUs
- Different chipsets — different PCIe lane counts
- Different PSU requirements — different power delivery

## Price Threshold Alerts

- M40 drops below $130 → buy signal
- Supermicro X9 board drops below $100 → buy signal
- EPYC 7xx2 drops below $40 → buy signal
- DDR4 32GB RDIMM drops below $20 → buy signal

## When All Tools Fail → Gemini Prompt

Use the `gemini-pricing-fallback` skill. Always include form factor warnings (2230 vs 2280 NVMe, 12GB vs 24GB GPU traps) and red flags (counterfeits, spoofed firmware).

## DealsDesk Intelligence Spec

Full requirements for the MRP/ERP intelligence system are in `references/dealsdesk-intelligence-spec.md`. This includes:
- Live pricing engine (Gemini fallback prompts for every component category)
- Fleet planning engine (phased build planner, capability per dollar)
- Compatibility engine (build validator, cross-platform checks)
- Inventory intelligence (deployment-aware allocation, gap analysis, lifecycle tracking)
- Reports & automations (daily price snapshot, fleet capability, purchase recommendation)