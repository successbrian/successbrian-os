# Procurement Checkpoint — Aug 10, 2026

## Live Pricing (gmktec.com + eBay)

| Component | Price | Change vs Aug 8 | Source |
|-----------|-------|-----------------|--------|
| K12 barebone | $379.99 | — | gmktec.com (sale, reg $559.99) |
| K12 64GB+1TB | $1,149.99 | — | gmktec.com pre-configured |
| EVO-X1 32GB/1TB | $1,149.99 | — | gmktec.com (single SKU, "Add to cart") |
| M6 Ultra barebone | $269.99 | — | gmktec.com (sale, reg $399.99) |
| EVO-X2 | $1,999.99 | — | gmktec.com (sale, reg $2,199.99) |
| EVO-X3 | $3,799.99 | — | gmktec.com (sale, reg $4,100.00) |
| DDR5 SODIMM 64GB kit | $1,042 weighted avg | ↑$192 | eBay 873 listings |
| DDR5 SODIMM 128GB | $1,349.99 | — | Crucial CT2K64G56C46S5 |
| DDR5 SODIMM 32GB used | ~$175 | — | eBay 773 listings |
| FIREBAT MN56 | UNAVAILABLE | — | All channels dry |

## eBay DDR5 SODIMM 64GB Inventory Distribution (873 listings, +95 from Aug 8)

```
$150-200:     1 listing
$200-250:     4
$250-300:     4
$300-400:     2
$400-500:     8
$500-600:    15
$600-700:    27
$700-800:    37
$800-900:   226  ← PRIMARY CLUSTER (unchanged)
$900-1000:  134
$1000-1500: 381  ← LARGEST CLUSTER (+47 from Aug 8)
$1500+:      34
```

**Inventory trend:** Supply expanding (+12% in 48h). Primary cluster ($800-900) stable at 226. Upper cluster ($1000-1500) growing — likely new listings entering at aspirational prices. Weighted avg skewed upward ($850→$1,042) by upper-cluster growth, NOT by primary-cluster movement. Realistic buy price still $850-950.

Condition: New dominant. Used: ~43 listings (4.9% of total — virtually no used market).
Brands: A-Tech (528), Crucial (68), Samsung (33), Kingston (24), G.SKILL (14)

## 32GB DDR5 SODIMM Inventory (773 listings, "2 modules" filter)
- Much healthier market — 773 listings at $140-210 range
- Makes M6 Ultra + 32GB build viable at ~$445 total

## GMKtec Site Behavior Notes

- **K12 8745HS page**: `/products/gmktec-k12-mini-pc-amd-ryzen-7-8745hs` → 404. Confirms 8745HS SKU discontinued. Only H255 ships.
- **K12 product links**: Redirect to `/collections/all` rather than individual product pages. Use "Choose Options" button on collection page (JS modal, not navigation).
- **EVO-X1**: Single SKU with "Add to cart" button directly on collection page — no config page. 32GB/1TB only.
- **Price increase banner**: Still active — 4+ days running. Historically triggers within 1-2 weeks of banner appearance.

## Alerts

- **DDR5 SODIMM supply expanding**: +95 listings in 48h — first sign of supply elasticity. Monitor for price softening.
- **Upper-cluster growth**: $1000-1500 cluster grew +47 listings. Could be new sellers entering high, not a signal of rising prices.
- **GMKtec banner 4+ days**: Imminent trigger. EVO-X1 at $1,149.99 may revert to $1,399.99 regular price.
- **FIREBAT MN56**: 2+ weeks with zero availability. Permanent removal confirmed.

## Scenario Summary (Updated)

| Scenario | Cost | GPU | Verdict |
|----------|------|-----|---------|
| EVO-X1 32GB/1TB | $1,149.99 | 890M (16CU) | ✅ BEST VALUE |
| K12 64GB+1TB | $1,149.99 | 780M (12CU) | ⚠️ Same price, weaker GPU |
| 2× M6 Ultra + 32GB | ~$890 | 760M (8CU) ×2 | ✅ Budget overflow |
| K12 bare + 64GB kit | ~$1,230 | 780M (12CU) | ❌ DO NOT BUILD |
| 1× EVO-X1 + 2× M6 Ultra | ~$2,040 | 890M + 2× 760M | ✅ Best spread |
| 2× EVO-X1 + 2× M6 Ultra | ~$3,190 | 2× 890M + 2× 760M | 🎯 Stretch goal |

## Recommendation (Unchanged from Aug 8)

Buy EVO-X1 32GB/1TB at $1,149.99 — best GPU-per-dollar. Never build from barebone + SODIMM at current DDR5 prices. M6 Ultra at ~$445 for budget overflow.
