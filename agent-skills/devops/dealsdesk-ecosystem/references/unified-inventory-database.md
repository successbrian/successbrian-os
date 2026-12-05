# Unified Inventory Database — DealsDesk Integration

**Created:** July 24, 2026 | **Session:** Altair + Brian | **Context:** 2x DL380s arriving, need single source of truth

---

## Problem Solved

Brian asked: *"we need a much better inventory tracking system... it needs to all be in one common database... and it can be part of the 'dealsdesk' system. we need to manage... what we own for our own infrastructure. what we are sourcing for our own infrastructure. what we are sourcing to flip. what we are sourcing to turn into ai products to sell at high margin. what we are sourcing as wholesale/returns/other"*

Previously: Fragmented markdown files (`INVENTORY.md`), context dumps, mental models.

**Solution:** Single SQLite database (`/home/successbrian/dealsdesk_inventory.db`) with 5-purpose classification, full relational schema, integrated with DealsDesk grading engine.

---

## Database Schema

### Core Tables

| Table | Purpose |
|-------|---------|
| `inventory_items` | Master item registry — every piece of hardware |
| `hardware_specs` | Normalized key-value specs (CPU cores, RAM, GPU VRAM, etc.) |
| `item_relationships` | Parent-child: DL380 contains 4x RTX 4090, rack contains nodes |
| `deployments` | Hermes profiles/services running on each item |
| `sourcing_pipeline` | Pipeline stage tracking for flip/ai_product/wholesale items |
| `financial_events` | Purchase, sale, repair costs, revenue — full P&L per item |

### 5-Purpose Classification (The Core Innovation)

Every item gets exactly ONE `purpose` — this drives all downstream workflows:

| Purpose | Meaning | Downstream Action |
|---------|---------|-------------------|
| `infra_self` | We own it, runs our infrastructure | Monitoring, maintenance, capacity planning |
| `infra_sourcing` | We're hunting for it to run our infra | DealsDesk infra sourcing engine hunts eBay/CL |
| `flip` | Buy low, sell high | DealsDesk grading → Buy Score → flip pipeline |
| `ai_product` | Build into $995 AI Node or similar | Product dev → preload Hermes → sell to SMBs |
| `wholesale` | Bulk lots for integrators | Lot listing → B2B outreach |
| `returns` | Customer RMAs, repair/refurb | Diagnose → reclassify as flip/refurb/scrap |

---

## Inventory Items Table — Key Columns

```sql
CREATE TABLE inventory_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE NOT NULL,           -- K11-ALPHA, DL380-01, FLIP-RTX-A6000-001
    name TEXT NOT NULL,
    category TEXT NOT NULL,             -- server, gpu, cpu, network, storage, chassis
    subcategory TEXT,                   -- dl380, rtx_4090, xeon_e5_v2, switch_10g
    ownership TEXT NOT NULL,            -- owned, rented, leased, incoming, consignment
    status TEXT NOT NULL,               -- deployed, staged, incoming, storage, repair, retired, flipped, testing, listing
    location TEXT,                      -- fridley_k11_alpha, fridley_loading_dock, warehouse_flip_bin_a
    purpose TEXT NOT NULL,              -- infra_self, infra_sourcing, flip, ai_product, wholesale, returns, refurb, scrap, unknown
    specs_json TEXT,                    -- Full JSON spec blob
    cost_basis REAL,                    -- What we paid
    current_value REAL,                 -- Estimated current market
    list_price REAL,                    -- Target sale price
    margin_target REAL,                 -- Target margin %
    acquired_date DATE,
    deployed_date DATE,
    flipped_date DATE,
    retired_date DATE,
    notes TEXT
);
```

---

## Current Population (Jul 24, 2026)

| Purpose | Count | Key Items |
|---------|-------|-----------|
| `infra_self` | 9 | K11-Alpha, K11-Bravo, 2x DL380 (incoming), Gamma, VPS, 2x Xeon, Switch |
| `infra_sourcing` | 2 | Xeon E5-2650 v2 (spares) |
| `flip` | 2 | Dell R740, RTX A6000 |
| `ai_product` | 1 | DL380 + 4x RTX 4090 appliance |
| `wholesale` | 1 | 20x Xeon Gold 6248R lot |
| `returns` | 1 | RTX 3090 artifacting |

**Total: 16 items** — covers all known assets from context dump + this session.

---

## Integration Points with DealsDesk

### 1. Infra Sourcing Engine → `inventory_items` (purpose = `infra_sourcing`)

```python
# infra_sourcing_engine.py already pushes to marketplace_listings
# NEW: Also insert/update inventory_items with purpose='infra_sourcing'
# When acquired: UPDATE purpose='infra_self', ownership='owned'
```

### 2. Grading Engine → `inventory_items` (purpose = `flip`)

```python
# When Buy Score ≥ threshold and we decide to buy:
INSERT INTO inventory_items (sku, name, category, purpose='flip', cost_basis=...)
# When sold:
INSERT INTO financial_events (item_id, event_type='sale', amount=+sale_price)
UPDATE inventory_items SET purpose='flipped', flipped_date=TODAY WHERE sku=...
```

### 3. AI Product Build → `inventory_items` (purpose = `ai_product`)

```python
# DL380-01 + 4x RTX 4090 = AI-PROD-DL380-GPU-001
# Track build cost in financial_events (type='build')
# When sold: type='sale', margin = sale - build_cost
```

### 4. Deployments Table → Hermes Profile Management

```sql
-- Already populated: 9 profiles on K11-Alpha with ports 30000-30008
-- Query: "What runs on K11-Alpha?" → SELECT * FROM deployments WHERE item_id = (SELECT id FROM inventory_items WHERE sku='K11-ALPHA')
```

---

## Query Patterns

### By Purpose (Primary Dashboard View)

```sql
SELECT purpose, COUNT(*) as count, 
       SUM(cost_basis) as total_cost,
       SUM(list_price) as total_list,
       AVG(margin_target) as avg_margin
FROM inventory_items 
GROUP BY purpose;
```

### Flip Pipeline Status

```sql
SELECT i.sku, i.name, i.status, i.cost_basis, i.list_price, i.margin_target,
       sp.stage, sp.notes
FROM inventory_items i
LEFT JOIN sourcing_pipeline sp ON sp.item_id = i.id
WHERE i.purpose = 'flip'
ORDER BY i.status, sp.stage;
```

### Infrastructure Capacity

```sql
SELECT i.sku, i.name, i.location, i.status,
       json_extract(i.specs_json, '$.ram_gb') as ram_gb,
       json_extract(i.specs_json, '$.planned_gpus') as gpus
FROM inventory_items i
WHERE i.purpose = 'infra_self' AND i.category = 'server'
ORDER BY i.location;
```

### Financial Summary

```sql
SELECT 
    SUM(CASE WHEN amount < 0 THEN amount END) as total_invested,
    SUM(CASE WHEN amount > 0 THEN amount END) as total_revenue,
    SUM(amount) as net_pnl
FROM financial_events;
```

### Relationships (What's Inside What)

```sql
SELECT parent.sku as parent, parent.name as parent_name,
       child.sku as child, child.name as child_name,
       r.relationship, r.quantity
FROM item_relationships r
JOIN inventory_items parent ON r.parent_id = parent.id
JOIN inventory_items child ON r.child_id = child.id;
```

---

## CLI Tool

**`/home/successbrian/inventory_db.py`** — Query helper

```bash
python3 inventory_db.py by-purpose
python3 inventory_db.py flips
python3 inventory_db.py ai-products
python3 inventory_db.py wholesale
python3 inventory_db.py returns
python3 inventory_db.py deployments
python3 inventory_db.py financials
python3 inventory_db.py relationships K11-ALPHA
```

---

## Next Steps (From This Session)

1. **Add hardware_specs rows** — Normalize CPU/GPU/RAM specs from specs_json
2. **Populate sourcing_pipeline** — Stage tracking for flip/ai_product items
3. **DealsDesk agent integration** — Auto-create inventory_items when grading engine says "BUY"
4. **Weekly sync cron** — Reconcile database with physical reality (what's actually on the dock)
5. **AnythingLLM upload** — Push inventory snapshot to knowledge base for agent queries

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| SQLite (not Postgres) | Single-file, portable, no server needed, embedded in scripts |
| 5-purpose enum | Brian's exact 5 categories — no more, no less |
| specs_json + hardware_specs | JSON for flexibility, normalized table for querying |
| SKU as natural key | Human-readable, sortable, matches physical labels |
| financial_events table | Full audit trail, enables P&L per item, per purpose |
| deployments table | Links hardware → Hermes profiles → services → ports |

---

## Related Files

| File | Purpose |
|------|---------|
| `/home/successbrian/dealsdesk_inventory.db` | The database |
| `/home/successbrian/inventory_db.py` | Query CLI |
| `scripts/infra_requirements.py` | Infra specs that drive sourcing (purpose=infra_sourcing) |
| `scripts/infra_sourcing_engine.py` | Hunts eBay for infra_sourcing items |
| `references/hardware-inventory-snapshot.md` | Previous markdown snapshot (now deprecated) |
| `references/995-box-supply-chain.md` | AI product build specs (purpose=ai_product) |

---

## Anti-Patterns to Avoid

- ❌ Don't create separate tables per purpose — single table + purpose enum
- ❌ Don't store inferred use cases — only Brian sets purpose
- ❌ Don't skip financial_events — every $ in/out must be traceable
- ❌ Don't use markdown as source of truth — database is canonical