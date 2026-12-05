# Pricing Discipline — Rules Established Aug 1, 2026

## NEVER Guess Prices
Brian will catch incorrect pricing immediately. The only acceptable sources:
1. `dealsdesk.price_reference` — query first, always
2. Gemini Pro — tag with source and date, note confidence
3. eBay manual search — Brian does this, not us

## Test Data Purge Protocol
DealsDesk left test data across 11 pricing tables (345 rows purged Aug 1). 
Before using ANY price:
- Check `source` column — if NULL or no source, it's test data. Delete it.
- Check `fetched_at` or date column — if stale (>30 days) or NULL, it's suspect.
- Empty tables are better than wrong tables.

## price_reference Schema
```sql
category, component_name, specification, condition, avg_price, min_price, max_price, source, fetched_at
```
All 28 current entries sourced from `Gemini Pro` with `fetched_at = 2026-08-01`.

## Gemini Pro Workflow
1. Query `dealsdesk.build_items WHERE item_status IN ('needed','priced')` for gaps
2. Group by component category (motherboard, CPU, RAM, storage, chassis, PSU)
3. Send clean prompt: "I need current US eBay pricing for [items]. Used/working. BIN + sold comps. Price per unit, source, date."
4. Store results in `price_reference` with source='Gemini Pro', fetched_at=today
5. Update `build_items.price_ea` and `builds.estimated_cost`

## Key Pricing Corrections (Aug 1)
- 32GB DDR4 UDIMM: $149 (PicClick BIN) → $50 (Gemini sold avg). Real market ~$75-90.
- Z390 board: $60 (PicClick) → $92.50 (Gemini). PicClick was low.
- 512GB NVMe Gen3: $18 (test data) → $45 (old Gemini) → $22.50 (new Gemini). Real is $25-45.
- E5-2680 v4: unpriced → $27.72 (Gemini BIN). Enterprise chips are cheap.

## 28 Verified Prices (Gemini Pro, Aug 1, 2026)
MOTHERBOARDS: Z390 ATX ($92.50), X79 Dual LGA2011 ($100), LGA1150 H81/B85 ($40)
CPUs: i3-4130/4170 ($10), E5-2650 v2 ($10), E5-2680 v4 ($27.72)
RAM: 32GB DDR4-3200 UDIMM ($50), 32GB DDR4-2400 ECC RDIMM ($30), 8GB DDR3 ECC RDIMM ($7), 32GB DDR3 4x8GB kit ($45)
STORAGE: 512GB NVMe Gen3 ($22.50), 256GB NVMe Gen3 ($14), 2TB NVMe U.2 Enterprise ($97.50), 480GB SATA SSD Enterprise ($35), 256GB SATA SSD ($25), 4TB SATA HDD Consumer ($55), 4TB SATA HDD Enterprise ($85)
SERVERS: Dell R730xd Barebones ($314), R730xd Complete ($775), R730xd Rails ($69)
CHASSIS/PSU/COOLING: 1U/2U Chassis w/PSU ($125), LGA1151 Cooler ($21.50), 500W ATX PSU ($37.50)
MISC: PCIe NVMe Adapter ($13), Intel 2.5GbE NIC ($35), BT Dongle ($10), mATX Case ($50)
