# Listing Monitor Architecture — Aug 12 2026 Design Session

## Context
Brian requested a function to check if eBay/Craigslist listings are still active, checking at least daily for changes. This captures the full architecture designed in that session.

## Current State (Aug 12 2026)
- **marketplace_listings**: 34K+ total, 950 active eBay (4 source variants), 58 active Craigslist
- **deal_pipeline**: 20 active deals (DISCOVERED/GRADED), all eBay
- **eBay Browse API**: Working via `ebay_client.py` + `ebay_price_monitor.py`
- **Craigslist**: Scrapes via `craigslist_scraper.py` (HTML + JSON-LD)
- **Gap**: No re-check mechanism exists — listings inserted once, never verified again

## Architecture Decision: Tiered Priority
Instead of checking all listings equally, use three tiers:

| Tier | Source | Count | Priority | Frequency |
|------|--------|-------|----------|-----------|
| 1 | deal_pipeline active deals | ~20 | CRITICAL | Every run |
| 2 | Top discounts (Steal/Insane, discount_pct >= 50) | ~50 | HIGH | Every run |
| 3 | All active marketplace_listings | ~1000 | MEDIUM | Sampled 100-200/run, rotate over 5-7 days |

## Platform-Specific Check Methods

### eBay — Browse API Item Detail
- **Endpoint**: `GET https://api.ebay.com/buy/browse/v1/item/{itemId}`
- **Auth**: OAuth client credentials (reuse `ebay_client.get_access_token()`)
- **Key fields returned**:
  - `price.value` / `price.currency` — current price
  - `condition` — condition string
  - `itemEndDate` — ISO timestamp, compare to NOW() for ended
  - `buyingOptions` array — includes "BEST_OFFER" if enabled
  - `seller.username`, `seller.feedbackPercentage`, `seller.feedbackScore`
- **Source ID parsing**: `marketplace_listings.source_id` format is `v1|{itemId}|{variation}`. Extract itemId (middle segment).

### Craigslist — Direct HTML Scrape
- **Method**: HTTP GET to listing URL (from `marketplace_listings.url`)
- **Parse for**:
  - Price: `.price` element or JSON-LD `offers.price`
  - Status flags: text containing "deleted", "flagged for removal", "expired", "removed"
  - No best_offer equivalent — but can detect "OBO" or "or best offer" in title/body
- **Rate limit**: Strict 1 req/sec. Use `requests.Session()` + `time.sleep(1)` between requests.
- **Headers**: Reuse `HEADERS` from `craigslist_scraper.py` (Mozilla UA).

## Database Changes

### New Table: listing_activity_log
```sql
CREATE TABLE listing_activity_log (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    check_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    old_price NUMERIC(10,2),
    new_price NUMERIC(10,2),
    old_status TEXT,
    new_status TEXT,
    change_type TEXT,  -- 'price_drop', 'price_increase', 'ended', 'removed', 'best_offer_added', 'best_offer_removed', 'condition_change', 'unchanged'
    raw_response JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_listing_activity_source ON listing_activity_log(source, source_id);
CREATE INDEX idx_listing_activity_check_at ON listing_activity_log(check_at);
```

### Updates to Existing Tables
- `marketplace_listings`: UPDATE `price`, `last_seen`, `status` on change
- `deal_pipeline`: UPDATE `acquisition_cost`, `status` when source listing changes (Tier 1 only)

## Change Detection Thresholds
- **Price drop**: new_price < old_price * 0.95 (5% threshold)
- **Price increase**: new_price > old_price * 1.05
- **Ended (eBay)**: itemEndDate < NOW()
- **Removed (CL)**: HTML contains deletion/flagged/expired language
- **Best Offer gained/lost**: `buyingOptions` array membership change

## Daily Report Format (Telegram)
See SKILL.md for full example. Key sections:
1. Tier 1 summary (deal pipeline)
2. Tier 2 summary (top discounts)
3. Tier 3 summary (sampled)
4. NET actionable count

## Deployment Spec
- **Schedule**: `0 6 * * *` (6am CDT daily)
- **Wrapper**: `/home/dealsdesk/run_listing_monitor.sh`
- **Delivery**: Telegram to Brian (chat_id 1116052367)
- **Execution**: `no_agent=True` cron with script wrapper for reliability
- **DB users**: `memory_writer` / `Mem0ry_Wr1t3!2026` for writes (same as ebay_price_monitor.py); `postgres` for DDL

## Integration Points
1. **procurement-pipeline** → feeds price changes to `pricing_history` and `procurement_targets.current_market`
2. **deal_pipeline** → updates acquisition_cost/status when source changes
3. **dealsdesk_agent.py** → reuses Telegram alerting, eBay auth, DB connection patterns
4. **ebay_price_monitor.py** → reuses price ceiling logic, Browse API patterns

## Open Questions (for implementation)
1. Should Tier 3 sampling be random or round-robin? (Round-robin ensures full coverage over N days)
2. Best Offer detection for Craigslist — parse title/body for "OBO"/"best offer"?
3. Alert threshold: only alert on Tier 1/2 changes? Or all price drops >10%?
4. Handle eBay variation IDs — some listings have multiple variations with different prices.