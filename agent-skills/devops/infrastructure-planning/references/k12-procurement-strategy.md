# K12/FIREBAT MN56 Procurement Strategy — OBSOLETE (Aug 2026)

> ⚠️ **STRATEGY MARKED OBSOLETE Aug 6, 2026.** The original two-wave K12 procurement plan assumed DDR5 SODIMM pricing at $150-200 per 64GB kit. Current reality is $550-915. The barebone + SODIMM build model is broken at these prices.

## ⚡ Why This Strategy Died

### Crucial Exits Consumer RAM (Dec 2025 — Confirmed 2026)
Micron announced it will **kill the Crucial consumer RAM brand** in 2026, ending 29 years in the business. This removes a top-3 DDR5 SODIMM supplier. Combined with AI/HBM consuming >60% of leading-edge DRAM wafer capacity, DDR5 SODIMM supply is structurally constrained with **no relief until at least 2028**.

Sources: Ars Technica (Dec 3, 2025), Tom's Hardware (Jan 12, 2026).

### DDR5 SODIMM Pricing — Then vs Now
| Metric | Original Plan (2025) | July 2026 | Aug 2026 |
|--------|---------------------|-----------|----------|
| 64GB DDR5 SODIMM kit | $150-200 | $550-650 used / $789-915 new | Same |
| 128GB DDR5 SODIMM (2x64GB) | $300-400 | $1,349.99 new | Same |
| K12 barebone price | $250-275 | $359.99 | $379.99 (gmktec.com) |
| K12 + 64GB total | $400-475 | ~$930-1,075 | ~$1,130 |
| K12 + 128GB total | $550-675 | ~$1,750 | ~$1,730 |

### GMKtec Price Warning
As of Aug 6, 2026, gmktec.com displays: **"Price increase coming soon — order now to lock in the current price!"**

## Original Two-Wave Strategy (REFERENCE ONLY — DO NOT EXECUTE)

### GMKtec K12
| Spec | Value |
|------|-------|
| CPU | Ryzen 7 H255 only (8745HS discontinued; product page 404'd) |
| GPU | Radeon 780M (12 CUs, 16GB dedicated VRAM) |
| RAM | 128GB DDR5 max (2x64GB SODIMM) |
| Network | 2x 2.5GbE, Oculink, USB4 |
| Base Price | $379.99 (gmktec.com Aug 2026, was ~$250-275) |

### FIREBAT MN56 — ⚠️ UNAVAILABLE (Aug 2026)
| Spec | Value |
|------|-------|
| CPU | Ryzen 8745HS (Zen 4) |
| GPU | Radeon 780M |
| RAM | 96GB DDR5 max (2x48GB) |
| Status | **NOT FOUND** — no listings on firebatpc.com, Amazon, or eBay. Likely discontinued or China-only. Remove from active procurement targets. |

### Wave 1: 2x K12 at ~$1,100/pair ❌ OBSOLETE
Reality Aug 2026: ~$3,460/pair (3.1× over target).

### Wave 2: 2x K12 at ~$250/machine ❌ OBSOLETE
Reality Aug 2026: ~$2,260/pair (4.5× over target).

## Current Strategy (Aug 2026): EVO-X1 Pivot

The barebone + SODIMM build model is broken. Buy systems with RAM included.

### EVO-X1 32GB/1TB — Best Value
| Metric | Value |
|--------|-------|
| Price | **$1,149.99** (gmktec.com, sale from $1,399.99) |
| APU | Ryzen AI 9 HX 370 (Strix Point) |
| GPU | Radeon 890M (16 CUs) |
| RAM | 32GB LPDDR5X (soldered) |
| Storage | 1TB NVMe included |

**K12 + 64GB ($1,130) vs EVO-X1 ($1,150):** For $20 more: 33% better GPU + 1TB NVMe included.

**K12 64GB+1TB ($1,149.99) vs EVO-X1 32GB/1TB ($1,149.99):** EXACT SAME PRICE. For $0 difference: EVO-X1 wins with 33% better GPU (890M vs 780M) + better CPU (HX 370 vs H255). K12 wins with socketed RAM (upgradable to 128GB) vs EVO-X1's soldered 32GB LPDDR5X. Choose by workload: GPU inference → EVO-X1. CPU inference needing >32GB → K12 64GB.

### EVO-X1 Pro (NEW Aug 2026)
- **$1,599.99** (sale from $2,299.99), Ryzen AI 9 HX 470, 890M, LPDDR5X
- Higher-tier Strix Point option above the base EVO-X1

### M6 Ultra — Budget Overflow
- $269.99 (sale from $399.99), Radeon 760M (8 CU)
- With 32GB used DDR5: ~$445 total

### Procurement Decision Matrix (Aug 2026)
| Option | Cost | GPU | Best For |
|--------|------|-----|----------|
| 1× EVO-X1 32GB | $1,149.99 | 890M (16 CU) | Primary inference |
| 2× M6 Ultra + 32GB | ~$890 | 760M (8 CU) | Overflow nodes |
| K12 + 64GB | ~$1,130 | 780M (12 CU) | NOT RECOMMENDED |

## Daily Analysis Workflow (Updated)
1. Check EVO-X1 32GB/1TB pricing (primary target)
2. Check M6 Ultra pricing (budget overflow)
3. Monitor DDR5 SODIMM but don't plan builds around it
4. Watch GMKtec price increase implementation
5. Track Crucial/Micron consumer RAM exit
6. Run EVO-X1 vs barebone+SODIMM comparison each check
