# DealsDesk Data Sourcing Strategy — July 2026

## What Works

1. **Craigslist RSS Feeds** — official, unblocked, real-time. Use for discovery.
2. **SearXNG** — aggregates multiple search engines, anonymizes IP. Discovery layer.
3. **eBay Finding API** — free, structured JSON via ebaysdk Python library. For sold prices.
4. **GovDeals** — open, public, weak anti-scraping. Best second source. High-value arbitrage.

## What's Dead

1. **Direct Craigslist scrapers** — WAF blocks within 3 requests
2. **Facebook Marketplace** — fully locked down, legal risk
3. **Proxy rotation** — Craigslist detects residential proxies quickly. Not worth it for our volume.
4. **Mercari/OfferUp** — heavily protected, actively hunt bots

## Strategy
- RSS feeds + official APIs > scraping
- Rate-limit to 15-30 min intervals — polite crawling stays under radar for free
- GovDeals is the untapped second source — focus there
- eBay API for sold prices to feed the grading engine's TWMA formula

## Architecture
Commercial tools (Tactical Arbitrage) use distributed proxy harvesting at massive scale.
We don't need that. Targeted precision with RSS + API + LLM cleaning is our advantage.
