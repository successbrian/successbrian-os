# Procurement Checkpoint — Aug 8, 2026

## Live Pricing (gmktec.com + eBay)

| Component | Price | Change vs Aug 6 | Source |
|-----------|-------|-----------------|--------|
| K12 barebone | $379.99 | — | gmktec.com (sale, reg $559.99) |
| K12 64GB+1TB | $1,149.99 | — | gmktec.com pre-configured |
| EVO-X1 32GB/1TB | $1,149.99 | — | gmktec.com (single SKU) |
| M6 Ultra barebone | $269.99 | — | gmktec.com (sale, reg $399.99) |
| EVO-X2 | $1,999.99 | — | gmktec.com (sale, reg $2,199.99) |
| EVO-X3 | $3,799.99 | — | gmktec.com (sale, reg $4,100.00) |
| DDR5 SODIMM 64GB kit | $850 avg | ↑$100 | eBay 778 listings |
| DDR5 SODIMM 128GB | $1,349.99 | — | Crucial CT2K64G56C46S5 |
| FIREBAT MN56 | UNAVAILABLE | — | All channels dry |

## eBay DDR5 SODIMM Inventory Distribution (778 listings)

```
$400-500:     8 listings
$500-600:    16
$600-700:    28
$700-800:    33
$800-900:   217  ← PRIMARY CLUSTER
$900-1000:  129
$1000-1500: 334  ← LARGEST CLUSTER
$1500+:      13
```

Condition: New (716), Used (43), Open box (19)
Brands: A-Tech (509), Crucial (51), Samsung (22), Kingston (20), G.SKILL (15)

## Alerts

- **GMKtec price increase banner ACTIVE**: "⚡Price increase coming soon — order now to lock in the current price!" — same as Aug 6, hasn't triggered yet
- **DDR5 SODIMM creep**: avg rose from $750 to $850 in 48 hours — structural AI memory demand spiral
- **FIREBAT MN56**: confirmed dead across all channels — remove from procurement targets permanently

## Scenario Summary

| Scenario | Cost | GPU | Verdict |
|----------|------|-----|---------|
| EVO-X1 32GB/1TB | $1,149.99 | 890M (16CU) | BEST VALUE |
| K12 64GB+1TB | $1,149.99 | 780M (12CU) | Same price, weaker GPU |
| 2× M6 Ultra + 32GB | ~$890 | 760M (8CU) ×2 | Budget only |
| K12 bare + 64GB kit | ~$1,230 | 780M (12CU) | DO NOT BUILD |

## Recommendation

Buy EVO-X1 32GB/1TB at $1,149.99 — best GPU-per-dollar. Never build from barebone + SODIMM at current DDR5 prices.
