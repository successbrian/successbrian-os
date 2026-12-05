# Gen9 Server Pricing Analysis (Aug 28, 2026)

## Database Market Data Summary

**Source:** `ecosystem_central.marketplace_listings` (scraped Aug 24-28, 2026)
**Total Gen9 server listings with price > $0:** 20

### DL360/DL380 Gen9 by RAM Tier

| RAM Tier | Count | Min Price | Max Price | Avg Price | Key Listings |
|----------|-------|-----------|-----------|-----------|--------------|
| **128GB** | 2 | $800 | $800 | $800 | DL360 2×E5-2680v4 28C/128GB/8×600GB SAS |
| **64GB** | 3 | $245.68 | $500 | $415.23 | DL360 E5-2698v4 64GB/7.2TB SAS/1.92TB SSD ($245); DL360 2×E5-2680v4 64GB ($500×2) |
| **32GB** | 2 | $150.42 | $151.07 | $150.75 | DL360 1×E5-2650v3 32GB no HDD ($150/$151) |
| **16GB** | 1 | $153.65 | $153.65 | $153.65 | DL360 2×E5-2650v3 16GB 4×3.5" caddys |
| **8GB** | 1 | $197 | $197 | $197 | DL360 2×E5-2640v4 8GB 1TB HDD |
| **Unknown/No RAM** | 11 | $2.95 | $449.50 | $198.76 | Caddies, cables, drives, "Servers" plural no spec |

### Best Listings by Value

| Listing | Price | Spec | Source | Deal Tier |
|---------|-------|------|--------|-----------|
| 28 Core DL360 E5-2698v4, 64GB, 7.2TB SAS + 1.92TB SSD | **$245.68** | E5-2698v4 (20C/40T), 64GB, massive storage | ebay | **GREAT_DEAL** |
| DL360 1× E5-2650 v3, 32GB, No HDD | **$150.42** | 32GB, v3 CPU | ebay | **GOOD_DEAL** |
| DL360 2× E5-2650 v3, 16GB, 4×3.5" caddys | **$153.65** | 16GB, 3.5" bays! | ebay | DROPPED |

### Missing Target Configs (Not in Database)

| Target Config | In DB? | Notes |
|---------------|--------|-------|
| DL380 Gen9 24-bay LFF + 256GB | ❌ | Only "DL380 Gen9 2U Servers" $150 (no spec) |
| DL360 Gen9 10-bay LFF + 256GB | ❌ | Max RAM in DB = 128GB (SFF) |
| DL380 Gen9 24-bay LFF + any RAM | ❌ | 12-bay LFF cable only ($29) |
| DL360 Gen9 10-bay LFF + any RAM | ❌ | DL360 128GB SFF only |
| Any Gen9 with 256GB RAM | ❌ | Max in DB = 128GB |

## 32GB DDR4-2400 ECC RDIMM Pricing

**Database findings (marketplace_listings):**

| Listing | Price | Part Number | Source |
|---------|-------|-------------|--------|
| Samsung 32GB DDR4 PC4-2400T ECC Registered | $20.50 | M393A4K40BB1-CRC0Q | ebay_typo_sniper |
| 32GB DDR4 SERVER RAM Samsung PC4-2400T ECC Registered | $54.00 | M393A4K40BB1-CRC0Q | ebay_typo_sniper |

**Part Numbers to Source:**
- HPE: 805353-B21 / 805351-B21 / 835975-B21
- Samsung: M393A4K40BB2-CTD / M393A4G40BB3-CWE
- Micron: MTA36ASF4G72PZ-2G6B1 / MTA36ASF4G72PZ-2G9E1
- SK Hynix: HMA84GR7MFR4N-UH / HMA84GR7DJR4N-XN

**Target: 8 modules (256GB total, 4 per socket) = ~$440-520**

## eBay API Status

**Rate Limited (429):** Live API calls failing with "Too many requests"
- OAuth token works (7200s expiry)
- Browse API /item_summary/search returns 429
- Need to wait or use different app credentials

## Seller Tracking Status

**BROKEN - Only 0.14% coverage:**
- `marketplace_listings`: 36,500+ listings, 50 with seller (0.14%)
- `marketplace_listings_staging`: 2,400+ listings, 0 with seller (no column)
- Only `ebay` source in `marketplace_listings` has any seller data (49/756)
- Top sellers are drive/part sellers (harddrivesonly, spicketriver_enterprise, jafatechstore)
- **Zero server sellers with multiple listings**

**Root Cause:** Scrapers don't extract seller field. `source_id` in staging contains eBay item IDs that could be used for API lookup.

## Refurbisher Direct Pricing (Estimated)

| Vendor | DL380 Gen9 24-bay LFF 256GB | DL360 Gen9 10-bay LFF 256GB |
|--------|------------------------------|------------------------------|
| **ServerMonkey** | $900-1,300 | $800-1,100 |
| **xByte** | $900-1,200 | $800-1,100 |
| **TechMikeNY** | $850-1,200 | $750-1,000 |
| **IT Creations** | Quote-based | Quote-based |
| **SaveMyServer** | $900-1,300 | $800-1,100 |

**eBay (riskier, no warranty):** $700-1,100 / $600-900

## Search Terms for Manual eBay Search

```
"DL380 Gen9 24 bay 256GB no CPU"
"DL380 Gen9 LFF 256GB barebone"
"DL360 Gen9 10 bay 256GB no CPU"
"DL360 Gen9 LFF 256GB barebone"
"HPE ProLiant DL380 Gen9 24 bay 256GB"
"HPE ProLiant DL360 Gen9 10 bay 256GB"
```

## Buyer Questions for Refurbishers

> Need: DL380 Gen9 24-bay LFF OR DL360 Gen9 10-bay LFF
> - 256GB DDR4-2400 ECC RDIMM (prefer 8×32GB)
> - HBA controller (P440ar in HBA mode or dedicated HBA) for ZFS
> - 2× PSU redundant
> - Rails included
> - iLO Advanced license preferred
> - Ship to [ZIP]
> - 1-year warranty
> - Qty: 1-2 units

## All-In Cost Projection

| Component | Cost |
|-----------|------|
| Refurbished DL380 Gen9 24-bay LFF, 256GB, no CPU, HBA | $900-1,300 |
| 8× 32GB DDR4-2400 ECC RDIMM (upgrade/spares) | $440-520 |
| **Total per node** | **$1,340-1,820** |

## Action Items

1. **Email xByte/ServerMonkey/TechMikeNY** with buyer questions template
2. **Manual eBay search** using 6 search strings above
3. **Compare quotes** — refurbisher warranty worth $100-200 premium
4. **Patch scrapers** to capture seller + shipping_cost on future eBay ingests
5. **Build seller reputation table** once 6+ months of seller data accumulated