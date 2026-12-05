# Build Tracking System (Aug 2026)

DealsDesk maintains build plans in `ecosystem_central.public` on PostgreSQL (not SQLite).

## Tables

### public.builds
One row per planned build:
- `id, name, description, priority (1-5), status (planning/priced/ordered/building/running/complete)`
- `estimated_cost` (NOT "budget" — that's tracked per-month in ecosystem_budget)
- `motherboard, cpu, ram_goal` — build-defining specs at top level

### public.build_items
Components per build:
- `build_id (FK), component_name, quantity, item_status (needed/priced/ordered/in_hand/installed)`
- `price_ea, ebay_item_number, notes`

### public.build_decisions
Audit trail:
- `build_id, decision_text, decided_by, created_at`

### public.ecosystem_budget
Monthly budget pool:
- `monthly_limit, month_start, spent_this_month, notes`
- One pool shared across ALL builds — priority 1 builds get funded first

## Key Queries

```sql
-- All builds with key specs
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM public.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT bi.* FROM public.build_items bi 
JOIN public.builds b ON b.id = bi.build_id 
WHERE bi.item_status = 'needed' 
ORDER BY b.priority, bi.id;

-- Monthly budget status
SELECT monthly_limit, spent_this_month, 
       monthly_limit - spent_this_month AS remaining 
FROM public.ecosystem_budget ORDER BY id DESC LIMIT 1;
```

## August 2026 Build Plan

Monthly budget: $1,600. Current plan: $1,573 planned, $27 remaining.

| Priority | Build | Est. Cost | Key Specs |
|:--------:|-------|----------:|-----------|
| 1 | SBOS/Lyra | $750 | i3-8350K, Z390, 128GB DDR4 |
| 1 | PostgreSQL DB Server | $1,500 | R730xd, 2x E5-2680 v4, 256GB ECC |
| 2 | X79 Boards #1-4 | $400/ea | 2x E5-2650 v2, 64GB DDR3 ECC |
| 3 | DealsDesk Node (3620) | $300 | Xeon E3-1220 v5, 64GB ECC |

## Pitfalls

- **Never call estimated_cost "budget."** Budget is the monthly pool in ecosystem_budget. Cost is what the build costs.
- **Each X79 board is a SEPARATE build.** Not "4x X79" — four individual builds, each with its own items.
- **Build IDs in monthly_plan_items may not match.** Older plans reference different build ID sequences.