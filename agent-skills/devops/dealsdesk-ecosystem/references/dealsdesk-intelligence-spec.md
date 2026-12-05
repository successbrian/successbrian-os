# DealsDesk Intelligence Spec — Altair
> Detailed intelligence spec including pricing, fleet planning, and board lifecycle.
>
> **Date:** 2026-07-30
> **User:** Altair (VP Infrastructure, Chief Opportunity Scout)

## Fleet Dashboard & Pricing

### M40 GPU Pricing (Used/Tested)
- Median Sold Price: ~$145.00
- Low End: $125-139 (fast-moving, China/US liquidators)
- High End: $180-258 (includes cooling shrouds, adapter kits)
- Buy signal: drops below $130

### NVMe 512GB Pricing (Used)
- Median Sold Price: ~$50.00
- Low End: $15-25 (2230 form factor, OEM pulls, unbranded)
- Mid Range: $45-55 (standard 2280, WD SN520/530, Micron 2200S)
- High End: $75-120 (Dell/Micron 3500 Gen4, refurbished)
- Red flags: firmware spoofed counterfeits, 2230 needing brackets

### Board Pricing
- X79 board (imported): ~$96 all-in
- Supermicro X10DRi (LGA 2011): ~$220-250
- Supermicro H11SSL-i Rev 2.0 (EPYC 7xx2): ~$475-525
- Supermicro X11DAi-N (LGA 3647 dual): ~$360-449

### CPU Pricing
- E5-2650 v2: ~$2 each (16 CPUs for $30)
- EPYC 7302P: ~$45 each
- Xeon Gold 6248R: ~$245-275 each

### RAM Pricing
- DDR3 16GB ECC RDIMM: ~$17 each
- DDR4 32GB ECC RDIMM: ~$35 each
- DDR4 64GB LRDIMM: ~$40+ each

### Per-Board BOM (Supermicro, 4 M40s)
| Component | Cost |
|-----------|:---:|
| Supermicro board | $96-480 |
| 2x E5-2650 v2 | $4 |
| 2x M40 24GB | $290 |
| Cooling shrouds + blowers | $30 |
| 8-pin EPS adapters | $10 |
| 4x 16GB DDR3 | $68 |
| 512GB NVMe | $50 |
| 1TB SSD | $45 |
| 2TB HDD | $35 |
| 1000W PSU | $80 |
| 1GbE NIC | $12 |
| Chassis | $60 |
| **Per board** | **$480-744** |

## Gemma 4 31B Deployment Matrix (FP16)
| Mode | Boards | GPUs | Context | Speed |
|------|:---:|:---:|--------|:---:|
| Fallback | 1 | 2 + DDR3 | 32K | 0.5-2 t/s |
| Fast | 2 | 4 | 32K | 1-3 t/s |
| Deep | 2 | 4 + DDR3 | 128K | 0.5-1.5 t/s |
| Max | 2 | 4 + DDR3 | 256K | 0.3-1 t/s |

## Gemma 4 26B A4B Deployment Matrix (Q8)
| Mode | Boards | GPUs | Context | Speed |
|------|:---:|:---:|--------|:---:|
| Fast | 1 | 2 | 32K | 5-8 t/s |
| Deep | 1 | 2 + DDR3 | 128K | 1-3 t/s |

## Phased Purchase Plan (EPYC Foundation)
1. Phase 1: H11SSL-i + EPYC 7302P + 64GB DDR4 + 1x M40 = ~$740
2. Phase 2: 2x M40 = ~$290 (Gemma4-31B FP16 unlock)
3. Phase 3: 2x M40 + 64GB DDR4 = ~$360
4. Phase 4: 2x M40 = ~$290 (full 8-GPU fleet)

## Board Lifecycle Triggers
When X79 board is pulled:
1. Detach GPU assignments
2. Deallocate model deployments
3. Migrate running models
4. Match CPUs to inventory
5. Check DealsDesk for CPU availability
6. Propose rebuild options
7. Flag for sale if no rebuild path

## Daily MRP/ERP Re-Run Cycle
1. Inventory check
2. Price check
3. Gap analysis
4. Budget check
5. Board lifecycle check
6. CPU matching
7. Purchase recommendation
8. Fleet optimization
9. Report to Altair