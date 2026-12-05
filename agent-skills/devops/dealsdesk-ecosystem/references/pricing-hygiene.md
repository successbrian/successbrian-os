# Pricing Hygiene (Aug 2026)

## Test Data Epidemic

As of Aug 1, 2026, DealsDesk's pricing tables contained **345 rows of test data** with no source attribution. All were purged. These tables were affected: `price_reference`, `price_history`, `price_tracking`, `sourcing_price_history`, `market_pricing`, `price_alerts`, `pricing_intelligence`, `alibaba_price_history`, `component_market_pricing`, `platform_price_history`, `procurement_price_alerts`, `price_snapshot_log`, `storage_sourcing_tiers`.

Future sessions MUST verify pricing freshness before trusting ANY price.

## Rules

1. **Every price needs source + date.** Insert into `price_reference` with `source` and `fetched_at`. No exceptions.
2. **No source = test data = delete it.** Before trusting any pricing table, verify rows have source attribution.
3. **Gemini Pro is a source tag, not verification.** Tag it, track accuracy over time, but don't treat it as confirmed until cross-checked against eBay.
4. **Query before proposing.** Query the database first. If no verified price exists, say so — don't guess.
5. **Brian knows the market.** If he says a price is wrong, it's wrong. Delete it. Don't argue.

## Clean Slate Verification

```sql
-- Check which pricing tables have data
SELECT table_name, COUNT(*) 
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('price_reference','price_history','price_tracking',
    'sourcing_price_history','market_pricing','price_alerts','pricing_intelligence')
GROUP BY table_name;

-- Verify source attribution
SELECT source, fetched_at, COUNT(*) 
FROM public.price_reference 
GROUP BY source, fetched_at;
```

## Current Verified Sources (as of Aug 1, 2026)

| Source | Status |
|--------|--------|
| Gemini Pro | Tagged, unverified — track accuracy over time |
| PicClick (eBay aggregator) | Unverified — scraping blocked, prices estimated |
| eBay completed/sold | GOLD STANDARD — but scraping currently blocked |

## DealsDesk Agent Note

DealsDesk's SOUL.md says it should "verify everything with hard data" but as of Aug 1 its pricing tables were all test data. This is a known gap — DealsDesk needs a real pricing pipeline, not test fixtures.