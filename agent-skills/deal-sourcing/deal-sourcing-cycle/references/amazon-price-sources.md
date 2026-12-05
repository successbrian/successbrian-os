# Amazon Price Sources (alternative to direct Amazon scraping)

Context: Brian asked whether a "PicClick-for-Amazon" exists and whether there's an Amazon API.
Answer: there is NO true PicClick-equivalent for Amazon (PicClick is an eBay listing mirror;
Amazon's ecosystem is price *trackers*, not listing mirrors). But there are working paths.

## The three sources that matter

1. **CamelCamelCamel** — free Amazon price tracker. Full price history per ASIN.
   - No official API, but scrapeable with a stable URL pattern: `camelcamelcamel.com/product/{ASIN}`.
   - Low bot risk (it already mirrors Amazon; you're not touching Amazon's front door).
   - Best FREE fallback for price *history*.

2. **Keepa** — the heavyweight. Price history + current price per ASIN. **Has a public API**.
   - Token-based, tiered/paid. The closest thing to a "legit PicClick for Amazon."
   - Returns full price history — which PA-API does NOT.
   - This is what most price-tracker tools actually use under the hood.

3. **Amazon Product Advertising API 5.0 (PA-API 5.0)** — the official API.
   - Requires an Amazon Associates (affiliate) account.
   - **Gatekeeper rule: generate 3 qualifying sales in first 180 days or API access is REVOKED.**
   - Returns buy-box price (current), NOT history.
   - Rate-limited to a few req/sec by account tier. Free, but the 3-sale rule kills it for pure scraping.

## Also on the shelf

- **Oxylabs / ScrapingBee / Bright Data** — paid scraping APIs that route around Amazon's bot wall.
  We already have an Oxylabs tool in crewai_tools (unused, no key). Paid — only if Amazon pricing becomes load-bearing.

## Key insight: these are ASIN trackers, not listing search

CamelCamelCamel/Keepa track a *specific* ASIN you already know. The workflow is:
"paste the Getorli/Peladn link → get its price history." It is NOT "scrape Amazon for all
Ryzen mini PCs under $300" — that requires PA-API or a paid scraper.

## Amazon bot defense is harder than eBay

Amazon uses device fingerprinting + behavioral signals, more aggressive than eBay's "pardon"
page. Direct Playwright scraping of Amazon works at low velocity + stealth, but for pricing
data the mirror route (CamelCamelCamel) is strictly safer and free.

## Recommendation (Brian's free-first rule)

- Scrape CamelCamelCamel for price history (free, no key, low bot risk).
- Treat Keepa as the paid upgrade only if Amazon pricing becomes load-bearing.
- PA-API only worth it if affiliate sales actually flow (he has affiliate streams: Oliabo etc.).
