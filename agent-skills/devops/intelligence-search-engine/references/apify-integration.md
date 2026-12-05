# Apify Integration Research

Apify is a managed cloud platform for web scraping. 59,000+ pre-built scrapers ("Actors") running on their infrastructure with managed proxies, anti-bot evasion, and CAPTCHA solving. Pay per use. Call via API.

## Pricing (as of Aug 2026)

| Plan | Monthly | Compute | RAM | Concurrent |
|------|---------|---------|-----|------------|
| Free | $0 (+$5 credit) | $0.20/CU | 16 GB | 25 |
| Starter | $29 | $0.20/CU | 64 GB | 32 |
| Scale | $199 | $0.16/CU | 256 GB | — |
| Business | $999 | $0.13/CU | 512 GB | — |

Compute Unit (CU) = 1 GB RAM for 1 hour.
Add-ons: datacenter proxy from $0.60/IP, residential proxy per GB, concurrent runs $5/run.

## Key Actors for Our Use Cases

### Social Media
- Instagram Scraper (apify/instagram-scraper): 360K users, 4.8★ — profiles, posts, reels, hashtags, comments, followers
- TikTok Scraper (clockworks/tiktok-scraper): 235K users, 4.8★ — videos, profiles, hashtags, comments
- Facebook Pages Scraper: 55K+ users — page posts, comments, events
- Facebook Comments Scraper: 30K+ users — post comments, reactions
- Twitter Scraper: 80K+ users — tweets, profiles, followers, search results
- LinkedIn Profile Scraper: 45K+ users — public profile data, experience, education
- LinkedIn Company Scraper: 25K+ users — company pages, employees
- YouTube Scraper: 40K+ users — video metadata, comments, captions
- Reddit Scraper: 35K+ users — posts, comments, subreddits

### Search & News
- Google Search Scraper: SERP results, titles, URLs, snippets, ads
- Google Trends Scraper: trend data over time, related queries
- Google News Scraper: news articles by keyword, date
- Bing Search Scraper: alternative search engine

### E-Commerce & Real Estate
- Zillow Scraper: listings, prices, descriptions, photos, agent info
- Realtor.com Scraper: same as Zillow, different source
- eBay Scraper: listings, sold prices, seller info
- Amazon Product Scraper: products, reviews, prices

### Financial & Government
- SEC EDGAR Scraper: company filings, 10-K, 10-Q, 8-K
- Yahoo Finance Scraper: stock prices, fundamentals, news
- Google Maps Scraper: business listings, reviews, phone numbers (100K+ users, 4.7★)

### Crypto
- CoinMarketCap Scraper: prices, market caps, volumes
- CoinGecko Scraper: same, different source

## Why Apify Solves Our Hard Problems

1. **IP Rotation:** Managed proxies, automatic rotation. No proxy pool to maintain. No Redroid.
2. **Anti-Bot Evasion:** Fingerprint rotation, browser headers, TLS fingerprints, CAPTCHA solving.
3. **No Infrastructure:** No Docker, no systemd services, no session files to nurse.
4. **Scheduling + Webhooks:** Cron scheduling. Results auto-delivered to webhook (n8n, our engine).
5. **MCP Server:** AI agents can call Actors directly via MCP protocol. Agent-driven scraping.
6. **x402 Protocol:** Pay per individual run. AI agents pay per scrape. No monthly commit.

## Cost Estimates at Starter ($29/mo)

- 1,000 Instagram profiles: ~$1.50
- 500 TikTok videos: ~$0.80
- 50 LinkedIn company pages: ~$0.60
- Facebook page with 200 posts: ~$1.00
- 100 Google searches: ~$0.50
- 100 Zillow listings: ~$0.40

Total for all hard platforms combined: ~$35-50/month.

## What Apify REPLACES

| Our Pain | Apify Solution |
|----------|---------------|
| Instagram daemon rate-limited 24/7 | Managed IPs, no session rot |
| Redroid maintenance + APK juggling | They handle mobile emulation |
| searxng_worker.py ×2 scraping web | Google Search Scraper — cleaner, no 429s |
| MSV scrapers (34 processes, kill overdue) | Single Actor, scheduled |
| people_enricher@1-4 hitting dead domains | URL dedup in our engine, fed by Apify |
| holehe 85 concurrent processes | Social media scrapers for profile checks |

## Integration With Our Engine

Apify is the "hard platform" backend. Our engine is the brain.
- Hard platforms (Instagram, Facebook, TikTok, LinkedIn, Google): engine → Apify API → JSON back
- Easy platforms (X, GitHub, Reddit, YouTube, SEC, arXiv): engine → direct API call
- The engine's pre-search gate and dedup layers run on our hardware, Apify just fetches
