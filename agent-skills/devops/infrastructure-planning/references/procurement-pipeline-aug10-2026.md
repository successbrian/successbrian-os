# Procurement Pipeline v2.0
**Built:** August 10, 2026 | **Last Updated:** August 10, 2026 (September extensions)
**Purpose:** Link inventory needs → pricing targets → eBay scrapers → pricing history — fully automated.

## Architecture

```
inv_inventory (status='needed')
        │
        ▼  procurement_sync.py (daily 6am, idempotent)
procurement_targets
        │
        ▼  auto-generate eBay queries (COALESCE fallback for null search_terms)
scraper_targets
        │
        ▼  DealsDesk scrapers log prices
pricing_history
        │
        ▼  update current_market
procurement_targets (status → 'found')
        │
        ▼  A2A alert to Altair
goal tasks auto-update
```

## Tables (ecosystem_central, owner: successbrian)

| Table | Purpose | Key columns |
|-------|---------|-------------|
| `procurement_targets` | What we need to buy | component_type, component_name, quantity_needed, target_price, current_market, status, search_terms |
| `scraper_targets` | eBay search queries | platform, search_query, filters, active, frequency |
| `pricing_history` | Price log | procurement_id, price_usd, source, url, captured_at |

## Script
`/home/successbrian/scripts/procurement_sync.py`
- Syncs inv_inventory (status='needed') → procurement_targets → scraper_targets
- Idempotent (safe to re-run, won't create duplicates)
- COALESCE fallback: if search_terms is null, uses component_name as search_query
- Output: grouped summary by component_type for A2A push
- Cron: `0 6 * * *`

## Status Flow
`searching` → `found` → `ordered` → `received`

## Active Targets (Aug 10, 2026 — 34 scraper targets)

### August Builds
| Type | Component | Qty | For |
|------|-----------|-----|-----|
| ram | 32GB DDR4-2666 non-ECC | 6 | HP ProDesks (3x 64GB) |
| ram | 16GB DDR4 ECC UDIMM | 4 | Node Echo (X11SSL-F) |
| ram | 32GB DDR3-1866 ECC REG | 16 | 2x X79 builds (8 sticks each) |
| chassis | Supermicro SC842TQ-665B | 1 | Node Echo |
| chassis | 4U Rackmount Case | 4 | X79 builds |
| psu | 1200W 80+ Gold | 4 | X79 builds |
| storage | 500GB+ SSD or HDD | 4 | X79 + spares |

### September Builds
| Type | Component | Qty | For |
|------|-----------|-----|-----|
| cpu | Xeon E5-2650 V2 | 2 | X79 boards #3-4 |
| ram | 32GB DDR3-1866 ECC REG | 8 | X79 boards #3-4 |
| chassis | 4U Rackmount Case | 2 | X79 boards #3-4 |
| psu | 1200W 80+ Gold | 2 | X79 boards #3-4 |
| storage | 1.92TB Enterprise SATA SSD (S3610/SM863) | 2 | DL380 #1 (RAID 1, PLP caps) |
| storage | 500GB+ SSD or HDD | 2 | X79 boards #3-4 |
| rack | 42U Open Frame Server Rack | 1 | Ecosystem rack |

### Integration with DealsDesk
1. Query `scraper_targets WHERE active=true` — this is the daily hunt list
2. Run eBay scrapers against `search_query` values
3. Log results to `pricing_history`
4. Update `procurement_targets.current_market`
5. When `current_market < target_price`, flag as `found`, alert via A2A
6. DealsDesk daily report: prices moved, deals found, stale targets (72h+ no listings)

## Pitfalls

- **component_pricing table is dead.** 17 rows, last updated May 23. Do not use it. Everything flows through procurement_targets now.
- **COALESCE patch required.** Old sync script failed on NULL search_query. Patched Aug 10 to use `COALESCE(pt.search_terms->>0, pt.component_name)`.
- **Always verify schema.** `ecosystem_central` owned by successbrian, not memory_writer. Use `sudo -u successbrian psql` for DDL.
- **Enterprise SATA ≠ SAS.** Intel S3610/SM863 are SATA with PLP capacitors, not SAS. SAS (PM1633a/PM1643) offers full-duplex but fans run louder on DL380s. For Postgres read-heavy workloads, enterprise SATA is the sweet spot.
