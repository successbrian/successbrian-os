# Hardware Inventory Snapshot — Jul 15, 2026

> Source: ecosystem_central.component_catalog + inv_inventory + this session's findings
> AnythingLLM DealsDesk workspace doc: dealsdesk-inventory-0e169880.json

## CPUs Owned

### Xeon E5-2650 v2 (16 units — CONFIRMED OWNED)
- **Socket:** LGA2011
- **Specs:** 8 cores / 16 threads, 2.6GHz base / 3.4GHz boost, 95W TDP
- **Acquired:** eBay lot, ~$30 total (~$1.88/unit)
- **Brian confirmed:** "the E5 2650 v2's for $30 is what is actually owned"
- **Note:** DDR3 era. Per Brian directive: don't use for $995 AI Node builds. Options: render farm, testing nodes, part-out.

### Xeon E3-1220 v5 (14-lot available — NOT YET OWNED)
- **Socket:** LGA1151
- **Specs:** 4 cores / 4 threads, 3.0GHz base / 3.5GHz boost, 80W TDP
- **Status:** Opportunity to acquire
- **Use case:** Web farm nodes, potential OptiPlex 7040 SFF swap candidates

### CPUs in component_catalog (reference table)

| SKU | Model | Socket | Cores/Threads | Status |
|-----|-------|--------|---------------|--------|
| CPU-RYZEN-9-5950X | Ryzen 9 5950X | AM4 | 16C/32T | Reference |
| CPU-XEON-E3-1220V5 | Xeon E3-1220 v5 | LGA1151 | 4C/4T | 14-lot available |
| CPU-XEON-E5-2650V2 | Xeon E5-2650 v2 | LGA2011 | 8C/16T | **16 owned ($30 lot)** |

## Inventory Items (inv_inventory)

| ID | Price | Status | Item |
|----|-------|--------|------|
| 1-5 | — | incoming | Bulk (listings 332945-332949) |
| 7 | $30 | owned | Listing 375867 |
| 9 | $1,800 | incoming | 90 Laptops Liquidation |
| 10 | $340 | incoming | FIREBAT MN56 R7-8745HS (AI inference) |
| 11 | $279.95 | incoming | Bosgame M4 Neo 7840HS (barebones) |
| 12 | $199.95 | incoming | BOSGAME P3 7640HS (barebones) |
| 13 | $250 | incoming | RTX 4060 Ventus 8GB OC |
| 14 | $90 | incoming | RTX 2070 8GB (for parts) |
| 15 | $180 | incoming | RTX 3060 Ti FE 8GB |
| 16 | $249.95 | incoming | Bosgame P3 R9 6900HX (barebones) |
| 17 | $535 | incoming | Alienware Aurora R12 (3060ti, i5, 32GB) |
| 18 | $110 | incoming | EVGA RTX 2080 Ti (not working) |
| 19 | $295 | incoming | Lot of 3 ThinkPad X1 Carbon |

## Open Purchase Orders
- **PO-2026-07-10-XEON:** Intel Xeon E5-2698 v4 — Target max $45.46. Open/unpaid.

## Builds
- **inv_builds:** Empty — no builds started

## Known Gaps
1. 16× E5-2650 v2 CPUs are DDR3 — excluded from $995 builds
2. No LGA2011 motherboards acquired for the Xeons
3. No RAM acquired for any builds
4. No cases/PSUs for Xeon builds
5. No build pipeline exists (inv_builds empty)
6. No inventory records for the 16 Xeons in inv_inventory (they're in component_catalog but not inv_inventory)

## Target: $995 AI Node
- SFF Tiny PC (8th gen Intel+, 16GB+): $80-120
- 2.5GbE NIC: $30-40
- SSD: $25-35
- Total cost: ~$200
- Sell price: $995
- Target: 13 boxes/month = $10K/mo
