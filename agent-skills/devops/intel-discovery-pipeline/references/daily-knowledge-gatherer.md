# Daily Knowledge Gatherer Pattern

## Purpose
Automated daily collection of intelligence from RSS feeds and public sources across multiple domains (crypto, forex, investing, business, AI, tech, regulatory) at a consistent low-load time (01:00) to feed the continuous learning loop.

## Implementation
- Script: `/home/dealsdesk/scripts/daily_knowledge_gather.py`
- Schedule: `0 1 * * *` (daily at 01:00) - selected as low-load slot via schedule orchestrator audit
- Storage: `public.intel_items` table with categorization and deduplication via URL hash
- Processing: Items marked as processed=True immediately for learning loop consumption

## Architecture
```
Sources (RSS/feeds) -> Fetcher (feedparser) -> Deduplicator (url_hash) -> 
Intel Items Table (scored, tagged) -> Learning Loop Analysis -> Research Questions -> Web Search/Extract -> Knowledge Growth
```

## Key Features
1. **Deduplication**: SHA256 URL hash prevents duplicate storage
2. **Categorization**: Each source tagged with domain (crypto, forex, ai, business, etc.)
3. **Baseline Scoring**: Default relevance=70, novelty=50, actionability=60 (adjusted by learning loop)
4. **Entity Awareness**: Designed to work with existing entity extraction in intel-discovery-pipeline
5. **Low Load**: Scheduled at 01:00 based on schedule orchestrator analysis (consistently 22-25 total jobs, 4-6 heavy)

## Source Categories (examples)
- **Crypto**: CoinDesk, The Block, CoinGecko news feeds
- **Forex**: Investing.com, DailyFX
- **Business/Investing**: Bloomberg, Reuters, Hacker News
- **AI**: MIT Tech Review, ArXiv cs.AI, Google News AI
- **Tech**: TechCrunch, VentureBeat, Wired
- **Regulatory**: SEC press releases, CFTC releases

## Integration with Learning Loop
- Items become available for hourly/daily analysis windows
- Learning loop categorizes items into: what we know/learned/don't understand/need to know
- Generates research questions from gaps
- Performs web search/extraction to answer questions
- Updates intel items with new insights/scores
- Continuous knowledge growth through structured cycling

## Maintenance
- Add/remove sources in SOURCES list in the script
- Adjust baseline scores per category if domain-specific tuning needed
- Monitor log file: `/home/dealsdesk/logs/daily_knowledge_gather.log`
- Verify insertion via: `SELECT COUNT(*) FROM public.intel_items WHERE fetched_at > NOW() - INTERVAL '24 hours'`