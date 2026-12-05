# Vendor Discovery Pipeline — Implementation Details

## Overview

The vendor discovery pipeline enables DealsDesk to find, verify, and enrich hardware deals from non-eBay sources. It complements the existing eBay deal scanner with 5 scraper modules, a local wholesale source (Core 4 Solutions), and arbitrage detection.

## Scraper Modules

### 1. jawa_gg_scraper.py
- **Source:** jawa.gg
- **Target:** GPU/CPU/memory listings
- **Key Features:** Spec verification, price cross-check against eBay sold comps
- **Pattern:** scrape() → parse() → validate() → save() → log()

### 2. wholesale_pallet_finder.py
- **Sources:** B-Stock, Liquidation.com, DirectLiquidation
- **Target:** Lot discovery, margin calculation, priority flagging
- **Key Features:** Scam detection, margin calculation, lot priority scoring
- **Pattern:** scrape() → parse() → validate() → save() → log()

### 3. craigslist_scraper.py
- **Source:** Craigslist
- **Target:** Workstations, RAM lots, GPU lots
- **Key Features:** RSS feeds, scam detection, workstation/RAM/GPU parsing
- **Pattern:** scrape() → parse() → validate() → save() → log()

### 4. vendor_enrichment.py
- **Sources:** All sources
- **Target:** Vendor profiles, reliability scoring, relationship mapping
- **Key Features:** Trust ratings, reliability scores, vendor profile building
- **Pattern:** scrape() → parse() → validate() → save() → log()

### 5. cross_channel_comparator.py
- **Sources:** All sources + eBay
- **Target:** Arbitrage detection, best-source identification
- **Key Features:** Price discrepancy analysis, BUY/SKIP recommendations
- **Pattern:** scrape() → parse() → validate() → save() → log()

### 6. Core 4 Solutions (Local Wholesale)
- **Source:** Core 4 Solutions, Eden Prairie MN (6450 Carlson Drive)
- **Type:** local_wholesale — no shipping cost, local pickup
- **Target:** Supermicro servers, Dell servers, HPE servers, server RAM, server storage, PSUs, motherboards, GPU servers, barebones servers
- **Key Features:** eBay store comparison (99.9% positive, 18.4K sales), off-market deal potential, relationship building
- **Pattern:** scrape() → parse() → validate() → save() → log()
- **Margin calculation:** No shipping cost ($0 vs $15 online). Fuel/travel cost ~$5-10 round trip from Fridley to Eden Prairie.
- **Contact:** info@core4solutions.com, (952) 548-5713, (855) 552-6734
- **Relationship status:** initial_contact — Brian to visit and build relationship

## Arbitrage Detection Logic

```
1. Find cheapest buy price across all channels
2. Find highest sell price across all channels
3. Calculate net profit: sell_price - buy_price - shipping($15) - fees(13%)
4. Apply 10% circuit breaker threshold
5. Flag BUY if net_profit > 0 and risk < threshold
6. Flag SKIP otherwise
```

**Core 4 exception:** When source is local_wholesale, shipping = $0. Fuel cost ~$5-10 round trip.

## Penny Routing

All grunt work routes to penny (qwen25_7b_q6):
- Scraping and extraction
- Price verification
- Scam detection
- Spec parsing
- Margin calculation
- Vendor scoring

Escalation only for:
- Content generation → d32 (deepseek_r1_32b_q6)
- Strategic analysis → g12 (gemma4_12b_q6)
- Complex enrichment → d70 (deepseek_r1_70b_q8)

## Integration Status — COMPLETE (Jul 26)

All 5 vendor discovery functions are integrated into `dealsdesk_agent.py` and called from `scan_cycle()`:

| Function | Line | Status |
|----------|------|--------|
| `run_jawa_gg_discovery()` | 2194 | ✅ Defined |
| `run_wholesale_pallet_discovery()` | 2268 | ✅ Defined |
| `run_craigslist_discovery()` | 2339 | ✅ Defined |
| `run_vendor_enrichment()` | 2410 | ✅ Defined |
| `run_cross_channel_comparison()` | 2487 | ✅ Defined |

**⚠️ Gap:** `run_arbitrage_detection()` is CALLED in scan_cycle() (line 2131) but the function body is NOT DEFINED yet. This will cause a `NameError` at runtime. Define the function next.

**⚠️ Gap:** `vendor_profiles` table does NOT exist in the database yet. The `vendor_reputation_score` and `vendor_scorecard` tables exist but `vendor_profiles` does not. Create it before running vendor enrichment.

The scrapers are wired into the financial loop (save_deal → grade → settle → reinvest → circuit breaker) via the cross-channel comparator's arbitrage INSERT.

## Database Tables

| Table | Purpose | Status |
|-------|---------|--------|
| vendor_discovery | Vendor discovery results | Exists |
| vendor_reputation_score | Vendor reliability scores | Exists |
| vendor_scorecard | Vendor scorecard data | Exists |
| arbitrage_opportunities | Cross-channel arbitrage findings | Needs creation |
| vendor_profiles | Vendor profiles and reliability scores | Needs creation |

## Configuration (dealsdesk.yaml)

```yaml
marketplaces:
  jawa_gg:
    platform_name: "Jawa.gg"
    platform_type: "marketplace"
    base_url: "https://jawa.gg"
    scraping_enabled: true
    rate_limit_per_hour: 30
  liquidation_com:
    platform_name: "Liquidation.com"
    platform_type: "wholesale"
    scraping_enabled: true
  direct_liquidation:
    platform_name: "DirectLiquidation"
    platform_type: "wholesale"
    scraping_enabled: true
  b_stock:
    platform_name: "B-Stock"
    platform_type: "wholesale"
    scraping_enabled: true
  allsurplus:
    platform_name: "AllSurplus"
    platform_type: "institutional"
    scraping_enabled: true
  core4_solutions:
    platform_name: "Core 4 Solutions"
    platform_type: "local_wholesale"
    base_url: "https://www.core4solutions.com"
    scraping_enabled: true
    rate_limit_per_hour: 30
    location:
      address: "6450 Carlson Drive, Eden Prairie MN 55346"
      phone: "(952) 548-5713"
      email: "info@core4solutions.com"
      hours: "Mon-Fri 8am-5pm"
    categories:
      - supermicro_servers
      - dell_servers
      - hpe_servers
      - server_ram
      - server_storage
      - server_psu
      - server_motherboards
      - gpu_servers
      - barebones_servers
    relationship_status: "initial_contact"
```