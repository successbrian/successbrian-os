# Pricing Verification Pipeline
## Built August 1, 2026

## The Flow
```
Craigslist/eBay scraper → flip_calculator (raw)
    ↓
fraud_check auto-classifies (SCAM/PLACEHOLDER/TOO GOOD/SUSPICIOUS/GOOD DEAL/CLEAN)
    ↓
TOO GOOD + SUSPICIOUS → human verification required
GOOD DEAL → Gemini pricing
CLEAN → ready to act
    ↓
Gemini prices stored in price_reference with source + date
    ↓
verification_chain logs every step
    ↓
price_reference_crosscheck compares Gemini vs existing reference
    ↓
Conflicts → Gemini resolves → prices updated
```

## Key Tables

### flip_calculator (public, ecosystem_central)
Core flip tracking. New dual-track columns (Aug 2026):
- ebay_asking_low/high/avg/count — active listings
- ebay_sold_low/high/avg/count — completed sales
- price_last_checked — freshness
- market_value — our target (prefers sold_avg, then asking_avg -10%, then Gemini)
- market_confidence — High/Medium/Low
- status: found → verified → purchased → listed → sold | archived | flagged

### price_reference (dealsdesk)
Canonical reference prices. Every row requires:
- source (Gemini Pro, eBay sold, PicClick, etc.)
- fetched_at (date)
- avg_price, min_price, max_price
- category, component_name, specification, condition

### verification_chain (dealsdesk)
Full audit trail: flip_id, check_type, passed, confidence, checked_by, details, created_at.
Check types: scraper_sanity, gemini_pricing, price_reference_crosscheck, gemini_price_resolution.

## Known Gemini Pro Discrepancies (resolved Aug 1)
- E5-2650 v2 and E5-2680 v4 prices were SWAPPED between sessions
- 32GB DDR4 UDIMM: $30 in one session, $50 in another → $50 confirmed
- 8GB DDR3 ECC: $45 in reference (was 4x8GB kit price) → $7.50/stick confirmed
- 256GB NVMe: $14-25 range, both partially right (raw vs recertified)
- Lesson: Gemini disagrees with itself across sessions. Always cross-reference.

## Archive Policy
Flip results that don't work (ask far exceeds market) are archived, not deleted.
- flip_archive table preserves pricing data forever
- Archived items excluded from fraud_check view
- Queryable for historical reference: "what did we say that Z590 board was worth?"

## Test Data Purge (Aug 1, 2026)
11 pricing tables cleaned — 345 rows deleted. Everything without source + date is suspect.
