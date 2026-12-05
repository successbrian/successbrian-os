# Procurement Pipeline Architecture — Aug 2026

Built Aug 10, 2026 to replace a broken component_pricing system (17 rows, last updated May 23). Links inventory needs → procurement targets → scraper queries → price history.

## Schema (ecosystem_central, public schema)

```
procurement_targets   — WHAT we need (synced from inv_inventory.status='needed')
scraper_targets       — WHERE to hunt (eBay search queries, auto-generated)
pricing_history       — WHAT was found (price log with timestamps)
```

## Tables

### procurement_targets
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | |
| inventory_id | FK→inv_inventory | Source need |
| build_id | FK→inv_builds | Which machine |
| component_type | TEXT | ram, cpu, gpu, case, psu, storage, chassis, rack |
| component_name | TEXT | Clean name (e.g. "32GB DDR4-2666 non-ECC") |
| quantity_needed | INTEGER | |
| target_price | NUMERIC | What we want to pay |
| max_price | NUMERIC | Absolute ceiling |
| search_terms | JSONB | ["eBay query 1", "query 2"] |
| current_market | NUMERIC | Latest scraped price |
| last_price_check | TIMESTAMPTZ | |
| status | TEXT | searching→found→ordered→received |

### scraper_targets
| Column | Type | Purpose |
|--------|------|---------|
| procurement_id | FK→procurement_targets | |
| platform | TEXT | ebay, amazon, newegg |
| search_query | TEXT | Exact eBay search string |
| filters | JSONB | {"condition":"used","sort":"price+shipping lowest"} |
| active | BOOLEAN | Flip to false when found |
| frequency | TEXT | daily, hourly |

### pricing_history
| Column | Type | Purpose |
|--------|------|---------|
| procurement_id | FK→procurement_targets | |
| price_usd | NUMERIC | |
| source | TEXT | ebay_bin, ebay_auction, etc. |
| url | TEXT | Listing URL |
| captured_at | TIMESTAMPTZ | |

## Sync Script

`/home/successbrian/scripts/procurement_sync.py` — runs daily at 6am via cron.

Three-phase sync:
1. `sync_inventory_to_targets()` — pulls inv_inventory WHERE status='needed', creates procurement_targets with auto-detected component_type, search_terms
2. `generate_scraper_targets()` — creates scraper_targets from procurement_targets.search_terms
3. `push_to_dealsdesk()` — generates summary for A2A delivery

### Pitfall: NULL search_query crash
When a procurement_target has empty search_terms JSONB array, `search_terms->>0` returns NULL, violating scraper_targets.search_query NOT NULL constraint.

**Fix:** Use `COALESCE(pt.search_terms->>0, pt.component_name)` to fall back to component name as search query.

```python
# WRONG — crashes on NULL
SELECT pt.search_terms->>0

# CORRECT — graceful fallback
SELECT COALESCE(pt.search_terms->>0, pt.component_name)
```

## Integration Pattern

```
inv_inventory (status='needed')
    │
    ▼ procurement_sync.py (daily 6am)
procurement_targets
    │
    ▼ auto-generated
scraper_targets (eBay queries)
    │
    ▼ DealsDesk scrapers run daily
pricing_history (logged prices)
    │
    ▼ update current_market
procurement_targets.current_market updated
    │
    ▼ if price < target_price → status='found'
A2A alert to Altair
```

## Usage

**Add a new need:**
```sql
INSERT INTO inv_inventory (status, condition, notes, build_id)
VALUES ('needed', 'used', '32GB DDR4-2666 non-ECC for ProDesk upgrade', 20);
```
Next sync run picks it up automatically.

**Query what's active:**
```sql
SELECT pt.component_type, pt.component_name, SUM(pt.quantity_needed) as total,
       pt.current_market, pt.status
FROM procurement_targets pt
WHERE pt.status = 'searching'
GROUP BY pt.component_type, pt.component_name, pt.current_market, pt.status
ORDER BY pt.component_type;
```

**Log a price finding:**
```sql
INSERT INTO pricing_history (procurement_id, price_usd, source, url)
VALUES (7, 38.50, 'ebay_bin', 'https://ebay.com/itm/...');

UPDATE procurement_targets
SET current_market = 38.50, last_price_check = now(), status = 'found'
WHERE id = 7 AND current_market <= target_price;
```
