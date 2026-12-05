# Build Tracking & MRP System — August 2026

## Database: ecosystem_central (PostgreSQL, localhost)
## Schema: dealsdesk
## Access: PGPASSWORD=*** psql -h localhost -U altair -d ecosystem_central

## Core Tables

### builds
Columns: id, name, description, priority (1-5), status (planning/priced/ordered/building/running/complete), estimated_cost, motherboard, cpu, ram_goal, notes, created_at, updated_at

### build_items
Columns: id, build_id (FK), component_name, quantity, item_status (in_hand/priced/ordered/needed/installed), price_ea, ebay_item_number, ebay_url, item_priority (1=required,2=desired,3=wishlist), notes

### build_decisions
Full audit trail: decision_text, decided_by, created_at

### build_workloads
What each build runs: workload, status (planned/deployed/migrated/retired), notes. Query to prevent double-planning:
```sql
SELECT b.name, bw.workload, bw.status FROM dealsdesk.build_workloads bw
JOIN dealsdesk.builds b ON b.id = bw.build_id WHERE bw.workload ILIKE '%penny%';
```

### ecosystem_budget
Monthly budget tracking: monthly_limit ($1600 default), month_start, spent_this_month

### price_reference
Verified pricing with source attribution: category, component_name, specification, condition, avg_price, min_price, max_price, source (Gemini Pro, eBay sold, etc.), fetched_at

## August 2026 Builds (as of Aug 1)

| Priority | Build | Status | Cost |
|----------|-------|--------|------|
| 1 | SBOS/Lyra | priced | $461 |
| 1 | PostgreSQL DB Server | priced | $1,040 |
| 1 | K11 Bravo | planning | $0 |
| 2 | X79 Board #1-4 | priced | $219/ea |
| 3 | DealsDesk Node (3620) | ordered | $23 |

## August Plan
- Existing plan: $1,170 (rack, DDR3, NICs, switch, chassis, rails — pre Aug 1)
- DealsDesk 512GB NVMe: $23
- SBOS/Lyra board + NVMe + cooler: $115
- SBOS/Lyra rack chassis + PSU: $125
- Total: $1,433. Remaining: $167

## Pricing Pitfalls
- **Test data:** DealsDesk left 345 stale rows across 11 pricing tables. All nuked Aug 1. Prices without source + date = delete on sight.
- **Single-source trap:** PicClick BIN had 32GB DDR4 UDIMM at $149. Gemini sold comps at $45-55. Always cross-reference.
- **Source tagging:** Every price must have a source column and fetched_at date so we track which sources hold up over time.
- **Storage sourcing_tiers:** The $18 NVMe, $10 SSD entries were test data. Deleted.

## Key Queries
```sql
-- All active builds
SELECT id, name, priority, status, estimated_cost FROM dealsdesk.builds ORDER BY priority, id;

-- What's unpriced
SELECT b.name, bi.component_name, bi.item_status FROM dealsdesk.build_items bi
JOIN dealsdesk.builds b ON b.id = bi.build_id WHERE bi.item_status = 'needed' AND bi.price_ea IS NULL;

-- Who runs what
SELECT b.name, bw.workload FROM dealsdesk.build_workloads bw
JOIN dealsdesk.builds b ON b.id = bw.build_id WHERE bw.status = 'planned';

-- Verified prices
SELECT * FROM dealsdesk.price_reference WHERE source = 'Gemini Pro' AND fetched_at = '2026-08-01';
```
