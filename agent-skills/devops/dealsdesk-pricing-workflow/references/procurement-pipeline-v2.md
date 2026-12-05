# Procurement Pipeline v2.0 — Architecture & Workflow
**Built:** August 10, 2026
**Tables:** ecosystem_central

## Architecture

```
inv_inventory (status='needed')
        │  procurement_sync.py (daily 6am)
        ▼
procurement_targets  ←──  links to inv_builds + goals
        │  auto-generate
        ▼
scraper_targets      ←──  eBay search queries from search_terms[]
        │  scrapers run
        ▼
pricing_history      ←──  every price logged (procurement_id, price_usd, source, url)
        │  update
        ▼
procurement_targets  ←──  current_market refreshed, status → found when < target
```

## Schema

### procurement_targets
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | |
| inventory_id | FK→inv_inventory | Source need |
| build_id | FK→inv_builds | Which node |
| goal_id | FK→goals | Which SBOS goal |
| component_type | TEXT | ram, cpu, gpu, case, psu, chassis, storage, rack |
| component_name | TEXT | Human-readable |
| quantity_needed | INTEGER | |
| target_price | NUMERIC | What we want to pay |
| max_price | NUMERIC | Absolute ceiling |
| current_market | NUMERIC | Latest scraped price |
| search_terms | JSONB | ["query1", "query2"] for eBay |
| status | TEXT | searching→found→ordered→received |
| priority | TEXT | critical, high, medium, low |

### scraper_targets
| Column | Type | Purpose |
|--------|------|---------|
| procurement_id | FK→procurement_targets | |
| platform | TEXT | ebay, amazon, newegg |
| search_query | TEXT | Exact eBay search string |
| filters | JSONB | {"condition":"used","sort":"price+shipping lowest"} |
| active | BOOLEAN | Flip false when found |
| frequency | TEXT | hourly, daily, weekly |
| avg_price_found | NUMERIC | |

### pricing_history
| Column | Type | Purpose |
|--------|------|---------|
| procurement_id | FK→procurement_targets | |
| price_usd | NUMERIC | |
| source | TEXT | ebay_bin, ebay_sold, ebay_search |
| url | TEXT | Listing URL |
| captured_at | TIMESTAMPTZ | |

## Daily DealsDesk Workflow

1. **Query hunt list:** `SELECT * FROM scraper_targets WHERE active=true`
2. **Run eBay searches:** For each target, search with `search_query` + `filters`
3. **Log prices:** `INSERT INTO pricing_history (procurement_id, price_usd, source, url)`
4. **Update market:** `UPDATE procurement_targets SET current_market=$1, last_price_check=now()`
5. **Flag deals:** If `current_market < target_price`, SET `status='found'`
6. **Report:** A2A message to Altair with summary

## Active Targets (Aug 10, 2026)

| Component | Qty | Type |
|-----------|-----|------|
| 32GB DDR4-2666 non-ECC | 6 | ram |
| 16GB DDR4 ECC UDIMM | 4 | ram |
| 32GB DDR3-1866 ECC REG | 16 | ram |
| Supermicro SC842TQ-665B | 1 | chassis |
| 4U Rackmount Case | 4 | chassis |
| 1200W 80+ Gold PSU | 4 | psu |
| 500GB+ SSD or HDD | 4 | storage |

Feeding: 3x HP ProDesks + Node Echo + 2x X79 nodes (August builds)

## Script: procurement_sync.py

Location: `/home/successbrian/scripts/procurement_sync.py`
Cron: `0 6 * * *` (daily 6am system crontab)

Functions:
- `sync_inventory_to_targets()` — pulls inv_inventory (status=needed) → procurement_targets
- `generate_scraper_targets()` — creates scraper_targets from search_terms JSONB
- `push_to_dealsdesk()` — generates summary for A2A delivery

Idempotent — safe to re-run. Uses `NOT EXISTS` guards to prevent duplicates.

## Multi-Channel Training Delivery

When sending system upgrades to DealsDesk:
1. **A2A message** — immediate, queued for next heartbeat
2. **AnythingLLM workspace #7** — persistent, searchable (write JSON + SQLite register)
3. **Disk file** — grep-able reference in `/home/successbrian/.hermes/profiles/altair/builds/`
