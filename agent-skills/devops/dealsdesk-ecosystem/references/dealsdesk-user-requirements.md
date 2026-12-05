# DealsDesk User Requirements — Altair
> What this agent needs from DealsDesk to grow the SBOS ecosystem.
>
> **Date:** 2026-07-30
> **User:** Altair (VP Infrastructure, Chief Opportunity Scout)
> **System:** SuccessBrian OS (SBOS)

## 1. Live Pricing Reports
DealsDesk must provide live eBay sold pricing for all tracked components:
- GPUs (M40, RTX 3090, RTX 4090, A6000)
- CPUs (E5-2650 v2, EPYC 7xx2, Xeon Gold 6248R)
- RAM (DDR3, DDR4 RDIMM, DDR4 LRDIMM 64GB, 3D-stacked)
- Storage (512GB NVMe, 1TB SSD, 2TB HDD)
- Motherboards (X79, Supermicro X9/X10, EPYC SP3, LGA 3647)
- PSUs (1000W+ server)
- Chassis (E-ATX, 2U/4U server)
- Cooling (passive GPU shrouds + blowers)
- NICs (1GbE PCIe x1)

## 2. Fleet Planning
- Phased purchasing planner with budget constraints
- Build comparison matrix (EPYC vs X9/X10 vs Xeon 6248R)
- Cost per GPU, VRAM per dollar, tok/s per dollar
- Optimal model-to-GPU allocation per node

## 3. Compatibility Checking
- Socket compatibility (CPU ↔ motherboard)
- RAM type (DDR3 vs DDR4, ECC, slot count)
- GPU power (PSU wattage + PCIe power connectors vs GPU TDP)
- GPU physical fit (board has enough x16 slots)
- GPU power cables (M40 needs 8-pin EPS, not PCIe)
- Thermal (dual 250W GPUs need adequate airflow)
- PCIe generation (GPU at x8 vs x16, gen3 vs gen4)

## 4. Inventory Intelligence
- Deployment-aware allocation (which models run on which boards)
- Gap analysis (desired fleet state vs current inventory)
- Lifecycle tracking (purchase dates, power-on hours, MTBF)

## 5. Daily Reports
- Price snapshot (current market for all tracked components)
- Inventory status (what's in hand, pending, deployed)
- Fleet capability (what models can we run today?)
- Purchase recommendation (next best buy given budget + inventory)
- Compatibility alert (flag incompatibilities when new items arrive)
- Memory optimization (LRDIMM price drops, high-RAM node needs)

## 6. Board Lifecycle Management
When a board is pulled from active deployment:
1. Detach all GPU assignments
2. Deallocate all model deployments from that board
3. Migrate running models to other boards
4. Match board's CPUs to available inventory
5. Check DealsDesk for CPU availability listings
6. Propose rebuild options (X79→new build, EPYC, other ecosystem)
7. If no rebuild match: flag for sale/repurpose

## 7. The Core Loop
DealsDesk has: inventory + pricing + compatibility data
Altair has: intent + architecture + system library

Altair queries DealsDesk:
- "What can I build with $X?" → phased plan
- "What should I buy next?" → recommendation
- "Is this build compatible?" → pass/fail
- "What models can this fleet run?" → allocation
- "Which build option is best?" → comparison matrix

DealsDesk returns structured data.
Altair feeds into SBOS planning, telemetry, deployment.