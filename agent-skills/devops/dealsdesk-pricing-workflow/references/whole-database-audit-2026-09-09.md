# Whole-Database Deal-Quality Audit — Sep 9 2026

Session recipe for auditing EVERY `marketplace_listings` row (plus staging and
deal_pipeline) to separate real deals from the bucketized-`market_value` noise.

## Deliverable

- Script: `/home/dealsdesk/scripts/whole_database_audit.py`
- Run: `sudo -u postgres python3 /home/dealsdesk/scripts/whole_database_audit.py`
  (peer auth via `/var/run/postgresql` socket; the script runs as `postgres`).
- Writes `public.deal_quality_audit` (recreated idempotently each run).
- DB: `ecosystem_central`.

## Live numbers (Sep 9 2026)

- 38,677 `marketplace_listings` rows; only 975 `active` (93% `dropped`).
- `deal_tier` stamped on 100% of rows: EXCELLENT_DEAL 18,877 / GREAT_DEAL 10,124 /
  DROPPED 3,119 / STEAL 2,811 / GOOD_DEAL 1,708 / MARGINAL 862 / REJECTED 558 /
  SNATCH 510 / DEAL 108.
- 843 rows had a bucket `market_value` (same value >=15x across distinct titles).
- 324 rows null `market_value`.
- 165 small parts; 11 dropdown scams.
- Only 15 listings had a confident EXACT reference match at >=50% discount.

## Bucket market_value examples (smoking gun)

| market_value | distinct titles | what it actually is |
|--------------|-----------------|---------------------|
| $125.00 | 618 | generic category average |
| $25.00 | 542 | generic category average |
| $931.45 | (RAM bucket) | stamped on Supermicro X9DRW motherboards |
| $1527.00 | (storage bucket) | stamped on a $40 2TB HDD |
| $279.00 | (mini-PC bucket) | stamped on a $19.98 charger |
| $285.19 | (GPU bucket) | stamped on a GPU *holder bracket* |

## Reference tiers + type maps

Three tables feed the reference index; only PURE single-type rows are kept.

- `dealsdesk.price_reference` (curated) — category→type via PRCAT2TYPE, but REJECT
  rows whose `component_name` resolves to 2+ component types (full-system/combo rows).
- `price_snapshot_log` (eBay sold/completed) — `category` column → CAT2TYPE.
- `sourcing_price_history` (structured) — `product_type` → PT2TYPE, plus
  `capacity_gb`/`speed_mhz`.

## Exact canonical matching

- `strip()` = remove non-alphanumeric, lowercase. "e5-2650 v2" → `e52650v2`.
- RAM key = `ddr{gen}{cap}gb{ecc}`, e.g. `ddr416gbecc`, `ddr332gbecc`.
- Purity filter: `detect_components(ref_text)` must return exactly ONE type for the
  reference to be indexed. This is what kills the "PowerEdge R640 + 2x CPU + 64GB"
  mislabeled-as-CPU rows.
- Combo: for each detected component type, look up its canonical key, SUM the MVs,
  then `discount = (sum - landed) / sum`.

## Ad-hoc verification (16/16 passed, then removed)

Pure-function assertions (no DB) run via `sudo -u postgres python3 <verify>`:
bare `t4`/`p40`/`m40` excluded from GPU keys; `gddr5`/`gddr6` not RAM; no RAM
capacity cartesian; ECC matched in space- and underscore-delimited forms;
Z87→motherboard; "I/O Shield Included" not a shield; "Socket Protector Cover"→cover;
"heat dissipation mount"→mounting_part; mobo+CPU→combo; 4TB<150 scam floor;
charger-for-mini-PC→charger; standalone I/O shield still detected.

## Regular-buyer routes (sourcing_suppliers, 45 rows)

Notable focused suppliers for routing commodity parts / bulk lots instead of
spending eBay Browse tokens: Core 4 Solutions (EPYC/DDR4/enterprise, trust 90),
Dallas Motherboard Flash Sale (bulk mobo, 70), 128GB SSD Bulk Sourcing (storage, 80),
GPU Liquidation Pro / Crypto Miner Buyback (gpu), pallet liquidators
(B-Stock, Liquidation.com, DirectLiquidation, PropertyRoom, etc.).
`flip_customers` = 0 rows (empty — no regular buyer list yet).
