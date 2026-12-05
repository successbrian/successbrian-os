# Price Intelligence System — Jul 26, 2026

## Overview
DealsDesk now has a price tracking system to handle the 2026 memory and NAND price surges. Hardware pricing is volatile and must be verified weekly.

## Price Trackers (`/home/dealsdesk/scripts/price_trackers/`)

| Calculator | Purpose | Key Metric |
|------------|---------|------------|
| `ram_price_calculator.py` | 64GB DDR5 SODIMM across eBay, Amazon, Crucial, Kingston, Samsung, OWC | Cost per GB |
| `nvme_price_calculator.py` | 1TB, 2TB, 4TB NVMe SSD across 6 sources | Cost per TB |
| `gpu_price_calculator.py` | RTX 3090, 4090, 3080, 4080, 3070, 4070, RX 7900 XTX, 7800 XT | Price per TFLOP, Price per VRAM GB |
| `system_total_cost_calculator.py` | Base system + RAM + storage + GPU + accessories | Total build cost vs budget |
| `price_change_detector.py` | All tracked items in price_history | >10% change detection |

All calculators:
- Log to PostgreSQL `system_operations_log` (no file-based logs)
- Store history in `price_history` table
- Return structured dicts with `current_price`, `baseline_price`, `change_pct`, `best_source`, `alert`
- Callable with `--check` flag

## Weekly Verification Cron Job
- **Script:** `/home/dealsdesk/scripts/price_trackers/weekly_price_verification.py`
- **Cron:** `0 6 * * 1` (every Monday at 6am)
- **Command:** `cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk python3 scripts/price_trackers/weekly_price_verification.py --run`
- **Action:** Runs all 5 trackers, compares against last week's prices, logs to `system_operations_log`
- **Alerts:** Inserts into `price_alerts` for drops >15% and rises >20%
- **Flagging:** Items with >10% change are flagged in the weekly report

## Budget Impact Integration (`budget_impact()`)
- **Location:** `dealsdesk_agent.py` line 1253
- **Input:** `build_config` dict (`base_price`, `ram_gb`, `storage_tb`, `gpu_model`, `accessories_price`)
- **Action:** Looks up current prices from `price_history` table
- **Returns:** Structured dict with `total_cost`, `remaining_budget`, `within_budget`, `items_over_budget`
- **Integration point:** Called by `route_model()` for hardware-dependent workloads (model_training, vision, content_production)

## Price History Dashboard (`get_price_history()`)
- **Location:** `dealsdesk_agent.py` line 1399
- **Input:** `item_name`, `days=30` (supports 30/60/90 day lookback)
- **Returns:** Price trend data, 30-day average, 90-day average, deviation from average, trend direction (rising/falling/stable)

## Integration with Existing Functions

### `check_circuit_breaker()`
- **Added:** `BUDGET_STALE` alert — flags when component prices have risen >25% since envelope was set
- **Location:** `dealsdesk_agent.py` line 657 (`_check_budget_staleness()`)

### `route_model()`
- **Added:** `budget_impact` check for hardware-dependent workloads (model_training, vision, content_production)
- **Location:** `dealsdesk_agent.py` line 1081

### `reinvest_profit()`
- **Added:** `_check_hardware_prices_before_reinvest()` — verifies reinvestment amount against current hardware prices before allocating
- **Location:** `dealsdesk_agent.py` line 745

## Database Schema

### `price_history`
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | Row identifier |
| item_name | VARCHAR(255) | Tracked item name |
| price | DECIMAL(10,2) | Current price |
| source | VARCHAR(100) | Retailer/source |
| checked_at | TIMESTAMP | When checked |

### `price_alerts`
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | Row identifier |
| item_name | VARCHAR(255) | Tracked item name |
| alert_type | VARCHAR(20) | BUDGET_STALE, PRICE_DROP, PRICE_RISE |
| price_change_pct | DECIMAL(5,2) | Percentage change |
| current_price | DECIMAL(10,2) | Current price |
| baseline_price | DECIMAL(10,2) | Baseline/reference price |
| created_at | TIMESTAMP | When alert was created |

### `price_reference`
| Column | Type | Purpose |
|--------|------|---------|
| item_name | VARCHAR(255) | Tracked item name |
| baseline_price | DECIMAL(10,2) | Reference/baseline price |
| source | VARCHAR(100) | Source of baseline |
| updated_at | TIMESTAMP | When baseline was set |

### `price_refresh_weeks`
| Column | Type | Purpose |
|--------|------|---------|
| week_start | DATE | Start of verification week |
| items_checked | INT | Number of items verified |
| changes_detected | INT | Number of >10% changes |
| alerts_created | INT | Number of alerts generated |

### `price_snapshot_log`
| Column | Type | Purpose |
|--------|------|---------|
| snapshot_id | UUID | Unique snapshot identifier |
| item_name | VARCHAR(255) | Tracked item |
| price | DECIMAL(10,2) | Price at snapshot time |
| source | VARCHAR(100) | Source |
| taken_at | TIMESTAMP | When snapshot was taken |

### `price_tracking`
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | Row identifier |
| item_name | VARCHAR(255) | Tracked item name |
| active | BOOLEAN | Whether tracking is active |
| created_at | TIMESTAMP | When tracking was set up |

## Key Pricing Data (2026)
- 64GB DDR5 SODIMM: $700-$1,150
- 1TB NVMe Gen4: $90-$135
- 2TB NVMe Gen4: $190-$349
- 4TB NVMe Gen4: $400-$600+
- EVO-X1 (32GB/1TB): $1,149.99
- EVO-X1 (64GB/1TB): $1,399.99
- EVO-X2 (128GB/1TB): $3,499.99
- K11 fully built (64GB): ~$1,234-$1,684

## Git Commits
| Phase | Commit |
|-------|--------|
| Phase 1 (Trackers) | b9e8c3d |
| Phase 2 (Weekly Cron) | 0fd0e2b |
| Phase 3 (Budget Impact) | d0a8a6d |
| Phase 4 (Price History) | 27f911b |
| Phase 5 (Integration) | ffd7e26 |