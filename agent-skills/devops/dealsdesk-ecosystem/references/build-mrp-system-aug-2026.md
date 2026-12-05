# Build Tracking MRP System — August 2026

## Schema
All tables in `ecosystem_central.dealsdesk` schema. Query as altair user.

### Core Build Tables
- **builds** — id, name, priority (1-3), status (planning/priced/ordered/building/testing/deployed/retired), estimated_cost, motherboard, cpu, ram_goal, description
- **build_items** — build_id FK, component_name, quantity, item_status (needed/priced/ordered/in_hand/installed), price_ea, ebay_item_number, item_priority (1=required, 2=desired, 3=wishlist)
- **build_decisions** — build_id FK, decision_text, decided_by, created_at — full audit trail
- **build_workloads** — build_id FK, workload text, status (planned/deployed/migrated/retired)
- **ecosystem_budget** — monthly_limit ($1600 for Aug 2026), spent_this_month

### Quick Queries
```sql
-- All builds
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM dealsdesk.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT b.name, bi.component_name, bi.item_status
FROM dealsdesk.build_items bi JOIN dealsdesk.builds b ON b.id = bi.build_id
WHERE bi.item_status = 'needed' ORDER BY b.priority;

-- Workload distribution
SELECT workload, COUNT(*) as instances FROM dealsdesk.build_workloads 
WHERE status = 'planned' GROUP BY workload ORDER BY instances DESC;
```

## August 2026 Active Builds (8 total)
| P | Build | Cost | Mobo | CPU | RAM |
|:-:|-------|-----:|------|-----|-----|
| 1 | SBOS/Lyra | $462 | ASRock Z390 Pro4 | i3-8350K | 128GB DDR4 |
| 1 | PostgreSQL DB Server | $1,040 | Dell R730xd | 2x E5-2680 v4 | 256GB ECC |
| 1 | K11 Bravo | TBD | GMKtec K11 | 780M | 96GB DDR5 |
| 2 | X79 #1-4 | $219/ea | X79 Dual LGA2011 | 2x E5-2650 v2 | 64GB DDR3 ECC |
| 3 | DealsDesk Node (3620) | $23 | Dell Precision 3620 | Xeon E3-1220 v5 | 64GB ECC |

## 10 Income Streams (reorganized Aug 2026)
**BUILD-TO-SELL:** 1. Gaming Builds, 2. AI Appliances, 3. Office/Home Systems
**MOVE MERCHANDISE:** 4. Hardware Flipping, 5. Pallet Flipping, 6. Component Sales
**CONTENT & SERVICES:** 7. Social Media, 8. Affiliate Sales, 9. Consulting, 10. Courses

## Sourcing → Router → Profit Flow
```
Sourcing (CL scraper, eBay, pallets)
    ↓
Inventory Pool
    ↓
Router: Ecosystem (our fleet) vs Profit (10 streams)
```
