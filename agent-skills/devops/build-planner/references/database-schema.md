# Build Tracking Database Schema
> All tables in `ecosystem_central` PostgreSQL, accessed as user `altair` on localhost.

## Core Build Tables

### public.builds
```sql
id SERIAL PRIMARY KEY
name TEXT
description TEXT
priority INTEGER (1=fund first, 3=fund last)
status TEXT (planning/priced/ordered/building/running/complete)
estimated_cost NUMERIC (what the build costs, NOT a budget allocation)
motherboard TEXT
cpu TEXT
ram_goal TEXT
created_at / updated_at TIMESTAMPTZ
```

### public.build_items
```sql
id SERIAL PRIMARY KEY
build_id INTEGER REFERENCES builds(id)
component_name TEXT
quantity INTEGER
item_status TEXT (needed/priced/ordered/in_hand/installed)
price_ea NUMERIC
ebay_item_number TEXT
ebay_url TEXT
notes TEXT
```

### public.build_decisions
```sql
id SERIAL PRIMARY KEY
build_id INTEGER REFERENCES builds(id)
decision_text TEXT
decided_by TEXT (brian/altair/dealsdesk)
created_at TIMESTAMPTZ
```

### public.ecosystem_budget
```sql
id SERIAL PRIMARY KEY
monthly_limit NUMERIC (default $1,600 as of Aug 2026)
month_start DATE
spent_this_month NUMERIC
notes TEXT
created_at TIMESTAMPTZ
```

## Pricing Tables

### public.price_reference
```sql
id SERIAL PRIMARY KEY
category TEXT (CPU/MOTHERBOARD/RAM/STORAGE/SERVER/CHASSIS/COOLING/PSU/etc.)
component_name TEXT
specification TEXT
condition TEXT
avg_price NUMERIC(10,2)
min_price NUMERIC(10,2)
max_price NUMERIC(10,2)
sample_count INTEGER
source TEXT (Gemini Pro / eBay sold / PicClick / DealsDesk scraper)
source_url TEXT
fetched_at TIMESTAMPTZ
```

**RULES:**
- source must be populated — no source = test data
- fetched_at older than 30 days = stale
- Delete rows with no source or no date

## Inventory Flow Tables (DealsDesk Original)

### public.build_instances
```sql
id SERIAL PRIMARY KEY
build_name TEXT
build_type TEXT
status TEXT
build_stage TEXT
stage_history JSONB
components JSONB
total_cost NUMERIC
spec_json JSONB
```

### public.inv_inventory
```sql
id SERIAL PRIMARY KEY
sku TEXT
status TEXT (available/allocated/owned)
location TEXT (warehouse/rack/node-name)
condition TEXT
notes TEXT
```

### public.inventory_movements
```sql
id SERIAL PRIMARY KEY
inventory_id INTEGER REFERENCES inv_inventory(id)
movement_type TEXT
from_location TEXT
to_location TEXT
quantity INTEGER
reference_type / reference_id TEXT/INTEGER
notes TEXT
created_at TIMESTAMPTZ
```

### public.build_inventory_link
```sql
id SERIAL PRIMARY KEY
build_id INTEGER REFERENCES build_instances(id)
inventory_id INTEGER REFERENCES inv_inventory(id)
component_name TEXT
quantity_used INTEGER
status TEXT
```

## Active Inventory (as of Aug 1, 2026)
- 2x GMKtec K11 barebones (sku 89, 90) — Ryzen 9 8945HS, 96GB DDR5, Radeon 780M
- 14x 128GB NVMe temp drives (NVMe-128GB-TEMP-01 through -14) — for node builds, return to pool when replaced
- 2x DL380p G8 (DL380P-G8-001, 002) — 2x E5-2670 v2, 128GB RAM
- 1x 128GB M.2 SATA III SSD (existing, id 50)
