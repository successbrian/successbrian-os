# MRP/ERP Patterns from InvenTree & Odoo — For DealsDesk Adaptation

## Sources
- **InvenTree** (LGPL-3.0): `inventree/InvenTree` on GitHub — 7.3K stars
- **Odoo** (LGPL-3.0): `odoo/odoo` on GitHub — 53K stars

## Patterns to Steal

### 1. Build Status Workflow (InvenTree)
InvenTree uses a proper state machine with status groups:
```
PLANNING → COMPONENTS_PRICE → PARTS_ORDERED → PARTS_RECEIVED → BUILDING → TESTING → DEPLOYED → RETIRED
```
BuildStatusGroups: ACTIVE_CODES, COMPLETE_CODES, CANCELLED. Transitions are logged. A build moves forward, never backward.

Our current statuses (planning/priced/ordered) are too flat. Adapt the full workflow.

### 2. BOM Templates → Build Instances (InvenTree)
InvenTree separates Part → BOM → Build:
- `Part` defines what's being built (e.g., "X79 Dual Compute Node")
- `BomItem` lists standard components for that part
- `Build` is an instance — "build 3 of X79 Node #2, started Aug 1"
- `BuildLine` links BOM items to a specific build with actual quantities

Our adaptation: `build_templates` + `build_template_items` for BOMs, individual `builds` reference a template.

### 3. Manufacturing Order State Machine (Odoo)
Odoo's `mrp.production` model: draft → confirmed → in_progress → done → cancelled.
Key fields: `priority` (0-3), `date_deadline`, `bom_id`, `product_qty`, `location_src_id`/`location_dest_id`.

Our adaptation: add `deadline_date`, `completed_at`, `priority` columns to `builds`.

### 4. StockItem + Movements (InvenTree)
Every inventory item has a location. Every move is tracked in `StockTracking`. When K11 Bravo gets a 4TB NVMe, the 128GB moves back to warehouse — that's a stock movement.

Our adaptation: `inventory_movements` table exists in public but empty. Need location tracking and automatic triggers.

### 5. Component Reservation (Odoo)
Odoo reserves stock for manufacturing orders before consumption. A reserved item is allocated but not yet consumed — visible in inventory but unavailable for other orders.

Our adaptation: add `reserved_for_build_id` column on inventory items.

### 6. Build Output (InvenTree)
A Build produces StockItems. When SBOS/Lyra is complete, it produces a "deployed node" with specs and workloads.

Our adaptation: `produces_asset` field on builds → links to the deployed system.

## What We Already Have (Aug 2026)
- `dealsdesk.builds` — name, priority, status, estimated_cost, motherboard, cpu, ram_goal
- `dealsdesk.build_items` — components with item_status (needed→priced→ordered→in_hand→installed)
- `dealsdesk.build_decisions` — audit log
- `dealsdesk.build_workloads` — per-build workload assignment
- `dealsdesk.ecosystem_budget` — monthly pool ($1,600)

## What DealsDesk Needs to Build Next
1. **Build status workflow** — replace flat status with state machine
2. **BOM templates** — avoid duplicating components across 4 X79 builds
3. **Inventory locations** — where is everything physically
4. **Stock movements** — track every component move
5. **Component reservation** — mark items as allocated to builds
