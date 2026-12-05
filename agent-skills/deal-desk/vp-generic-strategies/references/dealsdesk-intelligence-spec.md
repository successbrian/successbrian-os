# DealsDesk Intelligence Spec — Altair Requirements

> What Altair needs from DealsDesk to make intelligent build decisions with limited budget.
> Generated 2026-07-30 from Altair's session with Brian.

## 1. Decision Engine — "Which Build?"

### Input Data Needed
DealsDesk must have live pricing for:
- Motherboards: Supermicro X9DRi-F (LGA 2011), X10DRi, EPYC 7xx2 SP3 boards, LGA 3647 Xeon boards
- EPYC CPUs: EPYC 7xx2 series ($45 each target)
- DDR4 RAM: 32GB/64GB RDIMM used
- LGA 3647 boards
- PSUs: 1200W+ server, 4x PCIe 8-pin
- Cooling: passive GPU shrouds + blowers ($15-40 each)
- Chassis: 2U/4U server, 4+ GPU slots

### Comparison Matrix Columns
For each build option: CPU cost/node, motherboard cost, RAM cost/node, GPU capacity/node, VRAM/node, total cost/node, PCIe gen, platform age, resale value, total fleet cost.

### Decision Criteria (ranked)
1. Cost per GPU — lowest $/GPU wins
2. Capability per dollar — what models can each node run?
3. Time to deploy — what's already in inventory vs. what needs sourcing?
4. Platform longevity — supportable in 2 years?
5. Budget fit — does it fit remaining funds?

## 2. Live Pricing Engine

### Gemini Prompt Template (Fallback)
When eBay API unavailable or browser times out:
```
Search eBay sold listings for [COMPONENT]. Filter: used, working, Buy-It-Now, last 30 days.

Return:
- Median sold price
- Price range (lowest 5 sold to highest 5 sold, excluding outliers)
- Brand/model breakdown at each price tier
- Red flags (counterfeits, spoofed firmware, wrong form factor)
- Form factor warnings (e.g., 2230 vs 2280 NVMe, 12GB vs 24GB GPU traps)
- Power/cable requirements if applicable
- Recommendation: buy now / wait / avoid

Format: compact table. No commentary.
```

### Components to Price
- Supermicro X9DRi-F (LGA 2011, dual socket)
- Supermicro X10DRi (LGA 2011, dual socket)
- EPYC 7xx2 motherboard (SP3, used)
- LGA 3647 Xeon motherboard (used)
- 32GB DDR4 RDIMM (used, bulk)
- 64GB DDR4 RDIMM (used, bulk)
- 1200W+ server PSU (used)
- 2U/4U server chassis (4+ GPU)
- Passive GPU shroud + blower (per unit)
- 8-pin EPS to PCIe adapter (per unit)

### Price Threshold Alerts
- M40 drops below $130 → buy signal
- Supermicro X9 board drops below $100 → buy signal
- EPYC 7xx2 drops below $40 → buy signal
- DDR4 32GB RDIMM drops below $20 → buy signal

## 3. Fleet Planning Engine

### Phased Build Planner
Input: Budget constraint + target fleet size
Output: Optimal build order, what each phase unlocks

### Capability Per Dollar
- Fastest model per dollar spent
- Most VRAM per dollar
- Best tok/s per dollar
- Which build gives most new capability for next $500

## 4. Compatibility Engine

### Build Validator
Input: List of components for a single node
Output: PASS/FAIL with specific incompatibilities

Checks:
- Socket compatibility (CPU ↔ motherboard)
- RAM type (DDR3 vs DDR4, ECC vs non-ECC, slot count)
- GPU power (PSU wattage + PCIe power connectors vs GPU TDP)
- GPU physical fit (board has enough x16 slots)
- GPU power cables (M40 needs 8-pin EPS, not PCIe)
- Storage interface (M.2 slot, SATA ports)
- Chassis compatibility (board form factor in chassis)
- Thermal (dual 250W GPUs need airflow)
- PCIe generation (x8 vs x16, gen3 vs gen4)

### Cross-Platform Compatibility
When mixing platforms: different RAM types, different CPU sockets, different chipsets, different PSU requirements.

## 5. Inventory Intelligence

### Deployment-Aware Allocation
Which model runs on which board/GPU based on current inventory.

### Gap Analysis
Desired fleet state vs current inventory → missing components, cost to close gaps, priority order.

### Lifecycle Tracking
Purchase dates, power-on hours, MTBF estimates, replacement budgeting.

## 6. Reports & Automations

### Daily Reports
| Report | Trigger | Purpose |
|--------|---------|---------|
| Price snapshot | Daily 9am | Current market for all tracked components |
| Inventory status | Daily 9am | What's in hand, pending, deployed |
| Fleet capability | Daily 9am | What models can we run today? |
| Purchase recommendation | Daily 9am | Next best buy given budget + inventory |
| Compatibility alert | On inventory change | Flag incompatibilities when new items arrive |

### Automations
- Price drop alert → buy signal
- Compatibility check on every inventory addition
- Fleet optimization recalculation when inventory changes
- Lifecycle alert → replacement budgeting
- Budget tracker → spent/remaining/next phase

## 7. The Core Loop

DealsDesk = what we have + what it costs + whether it fits.
Altair = what we should build + why + what it runs.
Together = intelligent purchasing decisions with limited budget.

## 8. Immediate Next Steps

1. DealsDesk sources Supermicro X9/X10 board pricing
2. DealsDesk sources EPYC 7xx2 motherboard + DDR4 pricing
3. DealsDesk sources LGA 3647 board pricing
4. DealsDesk runs comparison matrix for all 4 options
5. DealsDesk outputs phased purchase plan for best option
6. Altair reviews and approves
7. Purchase order created in DealsDesk
