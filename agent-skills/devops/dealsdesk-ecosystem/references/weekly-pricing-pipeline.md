# DealsDesk Weekly Pricing Pipeline — Reference

**Deployed:** August 4, 2026
**Schedule:** Sunday 15:00 (3 PM) via `/etc/cron.d/dealsdesk-pricing`
**Script:** `/home/dealsdesk/scripts/weekly_pricing_pipeline.py`
**Log:** `/home/dealsdesk/logs/weekly_pricing.log`

## Pipeline Overview

Runs every Sunday at optimal time (after night shifts complete, system quiet, max RAM/swap available).

1. **Collect components** — All unique components from active builds needing prices (item_status = 'needed' or 'priced' with NULL/0 price)
2. **Query multiple sources** — eBay sold (1.0) + eBay listings (0.55) + Jawa.gg (0.95) + PCPartPicker (0.25) + CamelCamelCamel (0.20)
3. **Normalize** — Adjust for condition (used=0.80, like_new=0.92, very_good=0.85, etc.) and liquidity (high=1.05, medium=1.0, low=0.95)
4. **Consolidate** — Weighted median with IQR outlier rejection, confidence scoring (35-95%)
5. **Update dealsdesk.price_reference** — TRUE market value (weighted median of all sources)
6. **Update dealsdesk.build_items** — ASKING price (eBay listings median) for Buy Score computation
7. **Rank builds by Buy Score** — Buy Score = True Value / Asking Price × 100

## Key Design Decisions

- **System cron, not Hermes cron** — Brian's Jul 20 order: decouple from Hermes profiles
- **No agent, no Hermes, no model calls in orchestrator** — Pure Python, eBay/Gemini called as libraries
- **No Telegram delivery** — Brian confirmed: "no report needs to go to my phone"
- **eBay Browse API production key** — Active, OAuth 2.0 client credentials flow
- **Condition filtering** — Excludes 'new' (retail) and 'for_parts_or_not_working'
- **Liquidity tiers** — High (CPU/RAM/GPU), Medium (motherboard/SSD/PSU), Low (chassis/old gear)

## Sources (as of Aug 4, 2026)

| Source | Weight | Type | Status |
|--------|--------|------|--------|
| eBay Browse API (sold) | 1.0 | Transaction | ✅ Working |
| eBay Browse API (listings) | 0.55 | Asking price | ✅ Working |
| Jawa.gg GraphQL | 0.95 | Enterprise GPU | ✅ Working |
| PCPartPicker (scraping) | 0.25 | Historical trends | ✅ Working |
| CamelCamelCamel (scraping) | 0.20 | Amazon price history | ✅ Working |
| Amazon PA-API | 0.35 | Retail new | ❌ Requires creds |
| Newegg API | 0.35 | Retail new | ❌ Requires creds |
| Walmart API | 0.30 | Retail new | ❌ Requires creds |
| B&H API | 0.35 | Retail new | ❌ Requires creds |

## Pipeline Stages

1. **Collect** — unique components from active builds needing prices
2. **Query** — all enabled sources in parallel
3. **Normalize** — adjust for condition, liquidity, convert to "good used" baseline
4. **Consolidate** — weighted median with IQR outlier rejection
5. **Update DB** — `dealsdesk.price_reference` (TRUE price), `dealsdesk.build_items` (ASKING price)
6. **Rank** — Buy Score = True Value / Asking × 100
7. **Log** — structured output to log file

## Key Fixes Applied (Aug 4, 2026)

- **Removed broken scrapers** (Amazon, Newegg, Walmart, B&H) — all JavaScript SPAs, regex was catching noise
- **Fixed classification** — GPU check first, then CPU, RAM, SSD, etc.; "workstation" keyword now maps to chassis
- **Fixed `update_build_item_price`** — only updates `item_status='needed'`, uses asking_price not true_price
- **Fixed Buy Score formula** — True Value / Asking Price (not True/True = 100%)
- **Component names updated** to exact model numbers for eBay searchability (e.g., "Intel Xeon E5-2650 v2 2.60GHz 8-Core LGA2011")

## Performance

- Full fresh run: ~40s (33 components, dual eBay queries)
- Cached run: ~15s (only gaps filled)
- 33 components priced, 108 build_items updated across 21 builds

## Tables Touched

- `dealsdesk.build_items` — Updated with fresh `price_ea` (asking price)
- `dealsdesk.price_reference` — Upserted with market values (avg/min/max, sample_count, source JSON with breakdown)
- `dealsdesk.builds` — Read for ranking computation

## Permissions Required

```sql
GRANT ALL ON dealsdesk.build_items TO successbrian;
GRANT ALL ON dealsdesk.price_reference TO successbrian;
-- Run as altair user (table owner)
```

## Next Scheduled Run

Sunday August 10, 2026 at 15:00 CDT

## Next Steps

1. Add Amazon PA-API 5.0 credentials when available
2. Investigate Jawa.gg GraphQL schema for better GPU coverage
3. Add headless browser (Playwright) for retail price collection
4. Expand component catalog: DDR5, EPYC, H100, MI300