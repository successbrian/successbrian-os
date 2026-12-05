# Amazon & Alternative Price Sources (Sep 12 2026)

Context: eBay API quota is a known daily constraint (dead 12:00–00:00 PT). The
question arose: "is there a PicClick-equivalent for Amazon? is there an Amazon API?"
Answers below are durable domain knowledge for any future price-sourcing task.

## No true "PicClick for Amazon"

PicClick works because it's a lightweight eBay *listing* mirror. Amazon's
equivalents are *price-history trackers*, not listing browsers. They answer
"what's the price trend of this ASIN," NOT "browse all live Amazon listings in a
category."

## Amazon price-history / mirror sites

- **CamelCamelCamel** — canonical Amazon price tracker. Full history per ASIN.
  No official API, but scrapeable with a stable URL pattern
  (`camelcamelcamel.com/product/{ASIN}`). Low bot risk vs Amazon itself.
- **Keepa** — the heavyweight. Price history + deals, and it HAS a **public API**
  (paid, token/tiered). Returns full history + current price per ASIN. The
  closest thing to a legit "PicClick for Amazon."
- **PriceSpy / Idealo / PriceGrabber** — regional price-comparison sites that
  mirror Amazon prices but are region-locked and consumer-electronics focused.

## The Amazon API (gated)

- **Amazon Product Advertising API 5.0 (PA-API 5.0)** — the official one.
  Requires an Amazon Associates (affiliate) account. **Gate: must generate 3
  qualifying sales in the first 180 days or access is revoked.** Rate-limited by
  tier (a few req/sec). Returns buy-box price, not history. Free but fragile.
- **Keepa API** — paid, gives price HISTORY (which PA-API doesn't). What most
  price-tracker tools use under the hood.
- **Oxylabs / ScrapingBee / Bright Data** — third-party scraping APIs that route
  around Amazon's bot wall. Cost money. (Oxylabs tool already exists in
  crewai_tools, no key configured.)

## Bot-detection reality

- Amazon's bot defense is MORE aggressive than eBay's (device fingerprinting +
  behavioral signals). Raw Amazon scraping blocks faster.
- Same three levers as eBay: velocity, fingerprint, IP reputation. Residential
  proxy changes the game but costs money.

## Free-angles-first order

1. CamelCamelCamel scrape (free, no key, low bot risk)
2. Keepa API (paid upgrade — only if Amazon pricing becomes load-bearing)
3. PA-API 5.0 (free but 3-sale-in-180-days rule means it dies without affiliate sales)
4. Oxylabs/Bright Data (last resort, paid)

## Workflow implication

- Known-ASIN price history → CamelCamelCamel or Keepa.
- "Find all Ryzen mini PCs under $300" (listing discovery) → need PA-API or a paid
  scraper. Neither tracker does category search.
