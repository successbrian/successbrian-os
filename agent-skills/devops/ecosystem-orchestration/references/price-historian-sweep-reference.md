# Price Historian Sweep — Reference Notes (Aug 30, 2026)

## price_historian_sweep_daily.py — What It Does

Wrapper: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/daily_price_snapshot_cron.py`
Calls: `/home/dealsdesk/scripts/price_historian_sweep_daily.py --json`

- Finds SKUs already snapshotted today via `price_snapshot_log WHERE snapshot_date = CURRENT_DATE`
- Only processes missing SKUs (avoids duplicate entries)
- Updates `sourcing_price_history.last_checked` for processed SKUs
- Logs JSON status to stdout + returns exit code 0 on success
- Timeout: 1500s (25 min)

## Known eBay Rate-Limited SKUs

These return "RATE LIMITED at offset 0, stopping" and produce 0 clean listings:
- All CABLE variants (9 total): CABLE-PCIE-8PIN, CABLE-DUAL6-TO-8PIN, CABLE-SATA-TO-6PIN, CABLE-TESLA-FAN, CABLE-SUPERMICRO-PSU, CABLE-MINING-BREAKOUT, CABLE-PCIE-RISER, CABLE-SLIMSAS, CABLE-12VHPWR
- GPU-RX580-8GB, GPU-RX590-8GB
- CHASSIS-CSE-826, CHASSIS-2U-ATX-GENERIC

This is non-fatal — the script completes successfully and other SKUs are processed. These entries remain stale (>7d old) until the rate limit clears.

## sourcing_price_history Schema (confirmed Aug 30, 2026)

| Column | Type | Notes |
|--------|------|-------|
| id | serial | |
| sku | varchar | e.g. 'CPU-EPYC-7302', 'GPU-RTX3080-10GB' |
| product_type | varchar | CPU, GPU, RAM, Motherboard, pallet, Other |
| form_factor | varchar | |
| capacity_gb | integer | |
| speed_mhz | integer | |
| min_price | numeric | 80th-percentile price from eBay BIN |
| avg_price | numeric | 80% trimmed mean |
| last_checked | timestamptz | Primary freshness indicator |
| source_url | varchar | |
| created_at | timestamptz | |
| shipping_cost | numeric | |
| total_cost | numeric | min_price + shipping_cost |
| specs_json | text | |
| confidence_score | integer | |
| pcie_gen | integer | |
| gpu_tdp_w | integer | |
| gpu_vram_gb | integer | |
| gpu_architecture | text | |
| excluded_reason | text | |
| source_type | varchar | |

**No `current_price`, `last_source`, or `last_price` columns** — these column names don't exist. Use `min_price` and `last_checked`.

## Freshness Thresholds

| Age | Classification | Action |
|-----|---------------|--------|
| < 7 days | Fresh | OK |
| 7-30 days | Stale | Should refresh |
| > 30 days | Very stale | Must refresh before use |

## price_snapshot_log Schema

| Column | Type | Notes |
|--------|------|-------|
| sku | varchar | Primary key + snapshot_date |
| snapshot_date | date | Primary key |
| min_price | numeric | |
| avg_price | numeric | |
| shipping_cost | numeric | |
| total_cost | numeric | |
| source_url | varchar | |
| specs_json | text | |
| confidence_score | integer | |
| recorded_at | timestamptz | |

Today (Aug 30): only 6 entries — rate limiting significantly reduced today's snapshot coverage.
