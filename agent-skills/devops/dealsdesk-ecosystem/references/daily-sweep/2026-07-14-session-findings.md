# Deal Desk Daily Sweep — July 14, 2026 Session

## Working Database Connection

```python
# Use Unix socket (local PostgreSQL)
subprocess.run([
    "psql", "-h", "/var/run/postgresql", "-U", "successbrian",
    "-d", "ecosystem_central", "-A", "-t", "-c", sql
])
```

## Listing Status Distribution (Critical)

Most listings are NOT active:
- Total: 34,259
- Active: 23 (0.07%)
- Dead: 27,491
- Dropped: 6,727

## Tier Distribution (All Listings)

| Tier | Count |
|------|-------|
| Excellent Deal | 19,939 |
| Deal | 7,866 |
| Steal | 873 |
| Insane | 218 |
| Good | 600 |
| Good Deal | 595 |
| Marginal | 161 |

## X99-Relevant Deals Found (Active)

1. $20.0 - Mac Pro - Original Spec - Dual Xeon
2. $20.0 - Mac Pro - Original Spec - Dual Xeon
3. $50.0 - HP Z420 Workstation
4. $60.0 - HP Z320 Workstation

Keywords for X99 match: `xeon`, `x99`, `lga2011`, `e5-`, `precision`, `z440`, `r730`

## sourcing_price_history Schema

Columns (discovered via `SELECT * LIMIT 1`):
- id | sku | item_type | form_factor | capacity | speed | price | msrp | created_at | updated_at

Missing `recorded_at` column — use `created_at` instead.