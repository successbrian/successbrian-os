# component_scout.py eBay 429 Failure Pattern (verified 2026-08-30)

## Symptom

`component_scout.py` (used by `build_pipeline`) searches eBay Browse API for build components.
When it hits HTTP 429, the script has **no exponential backoff, no retry, no fallback** — it
returns 0 results for every component in the BOM. `build_pipeline` stalls because it cannot source parts.

## Verified failure (2026-08-29/30, ~38h outage window)

```
component_scout.py ran (twice — retried 22s apart)
HTTP 429 Too Many Requests on ALL 6 lookups for build #6:
  DDR3 ECC REG 16GB         → 429'd
  Tesla M40 24GB            → 429'd
  Supermicro 4U chassis      → 429'd
  LGA2011 narrow ILM cooler → 429'd
  PCIe 1GbE NIC             → 429'd
  Ubuntu 26.04              → 429'd
```

## Why eBay Browse API listings still came in

The main scraper (`source = 'eBay Browse API'`) uses a **different API endpoint/rate-limit bucket**
than the component search. Main listing ingestion was fine (39 new listings in 12h). The 429
only kills *search* (component_scout.py), not *listing ingestion*.

## Root cause

`component_scout.py` has a single eBay API key with no retry/backoff/fallback chain.
Multiple cron jobs share the same key = shared quota burnout. Pattern: "eBay 429/403 =
shared-quota burnout (6+ scripts share key), not auth."

## Fix needed

Add to `search_ebay()` in component_scout.py:
1. Exponential backoff: retry 429 responses with 30s, 60s, 120s delays
2. Scrapfly fallback: when eBay 429s, route through Scrapfly cloud browser
3. `sourcing_price_history` DB fallback (pre-populated by price-intelligence crons)

## DB fallback for sourcing

```sql
-- Pre-populated by price-intelligence crons, survives API outages
SELECT sku, min_price, avg_price, last_checked
FROM sourcing_price_history
WHERE sku ILIKE '%<model>%'
ORDER BY last_checked DESC
```

## Key diagnostic

```sql
-- Check if eBay API listings are still flowing
SELECT COUNT(*) FROM marketplace_listings
WHERE source = 'eBay Browse API'
  AND created_at > NOW() - INTERVAL '6 hours';
-- If > 0: API listing ingestion is fine, only search is 429'd
-- If = 0: full API outage, check key rotation needed
```

## Action to take

1. **High priority**: Add exponential backoff to `component_scout.py search_ebay()`
2. **Alternative**: Wire `sourcing_price_history` as automatic fallback when eBay search returns no results
3. SKILL.md needs a one-line pointer here — pending library-maintenance pass (SKILL.md at 100,235 chars, 1 line over 100K limit)
