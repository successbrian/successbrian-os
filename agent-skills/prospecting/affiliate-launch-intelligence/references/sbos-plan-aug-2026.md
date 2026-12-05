# SBOS Plan — Affiliate + Intelligence System (Aug 11, 2026)

Built in session with Brian. 7 goals, 18 projects, 25 tasks.

## SBOS Goal IDs

| Goal ID | Priority | Goal | Projects | Tasks |
|---------|----------|------|----------|-------|
| 1531 | critical | Custom Intelligence Search Engine — Replace SearXNG Pipeline | 5 | 8 |
| 1532 | critical | Free Intelligence Connectors — All Public APIs | 4 | 4 |
| 1533 | critical | Penny + Morpheus Extraction and Discovery Pipeline | 3 | 4 |
| 1534 | critical | Affiliate Launch Intelligence — MunchEye + JV + Launch Jacking | 6 | 9 |
| 1535 | high | Content Factory — Landing Pages + Reviews + Social | 0 | 0 |
| 1536 | high | Email Infrastructure — SES + Sequences + Tracking | 0 | 0 |
| 1537 | high | Audience Building — SEO Out-Content + YouTube + JV | 0 | 0 |

## Key Projects

### Goal 1531: Custom Search Engine
- Engine Pool (token buckets, circuit breakers) — project 415
- URL + Content Dedup Layer — project 416
- Pre-Search Gate (AnythingLLM + PG checks) — project 417
- Federated Node Search (20-node IP rotation) — project 418
- REST API + n8n Integration — project 419

### Goal 1532: Free Connectors
- Crypto + Financial APIs (SEC EDGAR, CoinGecko, etc.) — project 420
- AI Research + Social (arXiv, HN, Reddit, X) — project 421
- Government + Competitor (FB Ads, Wayback, Glassdoor) — project 422
- News + RSS Aggregator (50+ sources) — project 423

### Goal 1533: Penny + Morpheus
- Penny Extraction Pipeline — project 424
- Morpheus Discovery Engine — project 425
- Morpheus Feedback Loop — project 426

### Goal 1534: Affiliate Launch System
- MunchEye Scraper Hardening — project 427
- JV Page Auto-Scraper + Penny Extraction — project 428
- Vendor Quality Database + Blacklist — project 429
- Competitor Affiliate Intel — project 430
- Launch Jacking Automation — project 431
- Evergreen Content Planner — project 432

## Free Intelligence Sources Mapped

### Crypto (zero cost)
- CoinGecko API (30 req/min), CoinMarketCap (333 req/day), Etherscan (5 req/sec)
- Solscan, Blockchain.info, Dune Analytics (free SQL)

### Financial (zero cost)
- SEC EDGAR API (unlimited, no key), FRED API, BLS API, Treasury.gov

### AI/Research (zero cost)
- arXiv API (unlimited), HN Firebase API, Semantic Scholar, Papers With Code, Hugging Face

### Social (zero cost)
- Reddit PRAW + .json trick, X/Twitter xurl (1,500/mo free), YouTube transcript-api
- Instagram meta tags (free), Telegram Telethon (MTProto)

### Government (zero cost)
- County assessor scrapers, HUD homes, Fannie/Freddie REO, FB Ads Library API

### Competitor (zero cost)
- Wayback Machine CDX API, Glassdoor public, Indeed jobs, sitemap monitoring

### News (zero cost)
- RSS aggregator (50+ sources), Google News RSS, Medium/Substack RSS, Dev.to API

## Revenue Targets

| Phase | Source | Monthly |
|-------|--------|---------|
| 1 | Launch jacking (500 list, 2 launches/week) | $560 |
| 2 | Launch jacking (2,000 list, 2 launches/week) | $2,256 |
| 3 | Evergreen SEO (10 review pages) | $7,400 |
| Combined | | $9,656/mo |

## Architecture Principles

1. **Everything free first** — exhaustive free sources before any paid tool
2. **Penny extracts, Morpheus discovers** — two-model pipeline on our CPU hardware
3. **Feedback loop compounds** — Morpheus generates queries → search engine → more data → smarter
4. **n8n orchestrates, Python executes** — visual workflows, performant engine
5. **Single binary search engine** — no daemon chains, no blind spots, no cron-fired black holes
6. **Federated nodes for IP rotation** — 20 nodes = 20 IPs = no rate limits
7. **Build first, goal only what you can't build now**
