# Three-Tier Verification Pipeline

Built August 1, 2026. Pattern for verifying scraper data with limited API budget.

## Architecture

```
Scraper finds listing
    ↓
Tier 1: Penny Pre-Verify (FREE — hourly)
    SearXNG search for eBay sold comps
    Populates market_value if found
    Escalates to Tier 2 if no price found
    ↓
Tier 2: Gemini Verify (LIMITED — 4am daily, 10 credits)
    Reads actual Craigslist/ebay page
    Verifies price, specs, availability
    Records: verified / corrected / archived
    Once verified → NEVER re-enters Gemini queue
    ↓
Tier 3: Penny Monitor (FREE — every 6hr)
    Curls source_url, checks HTTP 200
    If dead → auto-archives
    If live → updates last_verified_at
```

## Database Functions

- `dealsdesk.get_verification_batch(N)` — returns top N unverified items, marks them verifying
- `dealsdesk.record_verification(id, price, specs, confidence, result)` — stores Gemini outcome
- `dealsdesk.get_penny_preverify_batch(N)` — returns items needing free pricing
- `dealsdesk.record_penny_result(id, price, specs, confidence)` — stores free tier result
- `dealsdesk.daily_verification_queue` — prioritized view of items needing Gemini
- `dealsdesk.penny_monitor_queue` — previously verified items needing URL health check
- `dealsdesk.free_verification_queue` — items with no market_value, try free tools first

## Key Rules

1. **Verified = forever.** Once Gemini verifies, the item drops out of the Gemini queue permanently. No 7-day re-entry.
2. **Free first.** Penny/SearXNG tries pricing before Gemini credits are spent.
3. **Quota tracked.** `dealsdesk.daily_api_usage` tracks requests per day with limits.
4. **Quality badges.** SOLD(14) > ASK(23) > est > NEEDS GEMINI. Prefer sold comps over asking prices.
