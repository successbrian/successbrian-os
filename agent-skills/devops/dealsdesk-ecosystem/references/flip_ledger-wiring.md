# flip_ledger Wiring — Implementation Details

## Schema

The `flip_ledger` table tracks realized flip profits for the financial feedback loop.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | integer (serial) | Auto-generated flip ledger entry ID |
| `deal_id` | integer | Reserved for future integer FK (currently 0) |
| `deal_uuid` | uuid | **NEW** — references `deal_pipeline.deal_id` (UUID) |
| `flip_status` | varchar | Current flip status (SETTLED, PENDING, etc.) |
| `gross_revenue` | numeric | Final sale price |
| `total_cost` | numeric | acquisition_cost + fl_cogs |
| `net_profit` | numeric | gross_revenue - total_cost |
| `profit_allocated_to_upgrade` | numeric | Amount routed to growth_upgrades envelope |
| `upgrade_id` | uuid | References `upgrade_goals.goal_id` (NOT id) |
| `accrual_status` | varchar | 'accrued' or 'pending' |
| `settled_at` | timestamptz | When the deal was settled |
| `created_at` | timestamptz | Auto-generated |

## Key Design Decisions

### UUID vs Integer Foreign Key

`flip_ledger.deal_uuid` stores the `deal_pipeline.deal_id` UUID value. The `deal_id` integer column is reserved for future use (currently set to 0 as placeholder). **Always use `deal_uuid` to reference deal_pipeline records.**

Similarly, `upgrade_id` references `upgrade_goals.goal_id` (UUID), NOT `upgrade_goals.id` (integer). The integer `id` column in upgrade_goals is a serial primary key that does NOT match the UUID foreign key used by upgrade_expenses.

### Integration with settle_deal_sale()

When a deal is settled, `settle_deal_sale()` inserts a row into flip_ledger with:
- `deal_uuid` = the deal_pipeline UUID
- `flip_status` = 'SETTLED'
- `gross_revenue`, `total_cost`, `net_profit` computed from settlement
- `profit_allocated_to_upgrade` = 0.00 (updated by reinvest_profit)
- `accrual_status` = 'accrued'

### Integration with reinvest_profit()

When profit is reinvested, `reinvest_profit()` updates the flip_ledger row:
- Sets `profit_allocated_to_upgrade` = growth_upgrades allocation amount
- Sets `upgrade_id` = the goal_id of the first planned upgrade funded by flip_revenue

## Pitfalls

1. **deal_uuid vs deal_id** — deal_id is integer (placeholder), deal_uuid is the actual FK to deal_pipeline. Always use deal_uuid for lookups.
2. **upgrade_id references goal_id (UUID)** — not the integer `id` column. Use `SELECT goal_id FROM upgrade_goals WHERE id = X` to get the UUID.
3. **profit_allocated_to_upgrade is updated AFTER insert** — the initial insert has 0.00; reinvest_profit updates it.
4. **flip_ledger is append-only** — never UPDATE or DELETE rows once committed. Use accrual_status to track state changes.