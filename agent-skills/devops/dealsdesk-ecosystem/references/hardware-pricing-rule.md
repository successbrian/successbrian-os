# MANDATORY: Hardware Pricing Rule

**Established Aug 11, 2026. Effective immediately.**

## The Rule

ALWAYS query `dealsdesk.price_reference` for hardware prices. NEVER use web_search.

Web search for hardware prices has been proven wrong repeatedly:
- E5-2680 v4: web search implied ~$45, DealsDesk says $21.50 (2x error)
- E5-2680 v2: web search implied ~$35, DealsDesk says $17.50 (2x error)
- DDR5 kits: web search says single 64GB sticks exist, they don't — only 2x32GB kits

## Workflow

```sql
-- Step 1: Query DealsDesk
SELECT category, component_name, specification, condition, 
       avg_price, min_price, max_price, sample_count, fetched_at::date
FROM dealsdesk.price_reference
WHERE component_name ILIKE '%search_term%'
ORDER BY fetched_at DESC;
```

**If found:** Use the `avg_price` as your quote. Note the `fetched_at` date for staleness.
**If not found:** INSERT a new row, THEN use the price. Never quote without DealsDesk backing.
**If stale (>30 days):** Note staleness, use as baseline, flag for refresh.

## Insert Pattern

```sql
INSERT INTO dealsdesk.price_reference 
  (category, component_name, specification, condition, 
   avg_price, min_price, max_price, sample_count, source)
VALUES 
  ('CPU', 'Intel Xeon E5-2650 v2', 'LGA2011, 8C/16T, 2.6GHz, 95W, Used', 'used',
   12.50, 10.00, 17.00, 8, 'ebay-sold');
```

## Key Prices (Aug 2026)

### Trading Tower Components
| Component | Price |
|-----------|-------|
| E5-2630L v2 (6C, 60W) | $8 |
| E5-2650 v2 (8C, 95W) | $12.50 |
| E5-2643 v2 (6C, 3.5GHz) | $15 |
| E5-2667 v2 (8C, 3.3GHz) | $18 |
| E5-2680 v2 (10C, 2.8GHz) | $17.50 |
| E5-2690 v2 (10C, 3.0GHz) | $22 |
| Supermicro X9SRL-F | $65 |
| DDR3 ECC 16GB (Samsung) | $8.50 |
| DDR3 ECC 16GB (Hynix) | $7.50 |
| DDR3L ECC 16GB (1.35V) | $9 |
| DDR3 LRDIMM 32GB | $18 |
| Quadro K620 (2GB) | $22 |
| Quadro K1200 (4GB) | $35 |
| GT 710 (2GB) | $18 |
| PCIe to M.2 NVMe adapter | $8 |

### Inference Node Components
| Component | Price |
|-----------|-------|
| EPYC 7742 (64C, 225W) | $420 |
| EPYC 7H12 (64C, 280W) | $520 |
| EPYC 7702 (64C, 200W) | $380 |
| Supermicro H11SSL-i (SP3, ATX) | $280 |
| Supermicro H11DSi (SP3, Dual) | $350 |
| Xeon Gold 6258R (28C) | $280 |
| Xeon Gold 6248R (24C) | $240 |
| Xeon Gold 6240 (18C) | $120 |
| Samsung DDR4 ECC 32GB-3200 | $45 |
| Samsung DDR4 ECC 32GB-2933 | $38 |
| SK Hynix DDR4 ECC 32GB-3200 | $42 |
| Samsung DDR4 ECC 64GB-3200 | $90 |
