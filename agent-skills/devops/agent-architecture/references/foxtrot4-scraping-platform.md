# Foxtrot4 Scraping Platform (June 2026)

A dedicated scraping machine (32GB RAM, 120GB SSD) running city-specific obituary and enrichment pipelines 24/7. Connects to the same `ecosystem_central` database on K11-Alpha via Tailscale.

## Access

```bash
ssh foxtrot4@foxtrot4.tail957751.ts.net
```

Tailscale IP: `100.74.113.109`, K11-Alpha Tailscale IP (for DB): `100.118.53.47`

## Directory Layout

```
~/scraping-platform/           # Main pipeline framework
├── scripts/
│   └── platform-scheduler.py # Cron daemon, runs ~15 jobs/day by schedule
├── config/
│   └── lead-source-strategy.md
├── pipelines/
│   ├── obituaries/
│   │   ├── obit-miner-v2.py           # Pioneer Press + Legacy.com obituary scraper
│   │   ├── legacy-guestbook-scraper.py # Legacy.com guestbook API scraper
│   │   ├── city-tagger.py             # Tag obits by city/region
│   │   ├── scraper.py                 # Generic raw HTML scraper → scrape_raw
│   │   └── obit-llm-extractor.py      # LLM-based name extraction from raw
│   ├── enrichment/
│   │   ├── extractor.py               # scrape_raw → regex extraction → oliabo_leads
│   │   ├── email-shared-resolver.py   # holehe resolves shared emails across leads
│   │   ├── email-quality-manager.py   # Validate and score extracted emails
│   │   └── lead-cross-enricher.py     # SearXNG name+company → LinkedIn/email
│   ├── rss-news-scraper.py
│   ├── news-trigger-scraper.py
│   └── forum-intent-monitor.py
├── utils/
│   └── db.py                  # psycopg2 connection (host=100.118.53.47, same creds)
└── logs/

~/scraping-tools/              # City-specific scraping tools
├── scripts/shared/
│   ├── frazer-scraper.py      # Frazer CMS sitemap scraper (reusable per city)
│   └── guestbook-scraper.py   # Legacy.com guestbook scraper (reusable per city)
├── scripts/{chicago,nashville,atlanta}/
│   ├── frazer-scraper.py      # City-specific Frazer targets
│   └── guestbook-scraper.py   # City-specific guestbook targets
├── config/{chicago,nashville,atlanta}/
│   └── frazer_targets.json    # Known Frazer CMS funeral homes per city
├── scripts/frazer-obit-scraper.py  # Standalone nationwide Frazer finder
├── scripts/mn-newspaper-obit-scraper.py  # MN newspaper obituaries via sitemaps
├── scripts/discover-city-frazer.py  # Auto-discover Frazer homes for any city
├── scripts/search-frazer-nationwide.py  # Nationwide Frazer CMS discovery
└── scripts/june24-daily-send.py    # Email send pipeline
```

## Database Connection

All scripts use `~/scraping-platform/pipelines/utils/db.py`:

```python
DB_CONFIG = {
    'host': '100.118.53.47',    # K11-Alpha Tailscale IP
    'port': 5432,
    'dbname': 'ecosystem_central',
    'user': 'memory_writer',
    'password': 'Mem0ry_Wr1t3!2026',
}
```

Same database, same credentials as Alpha's people-discovery pipeline.

## Platform Scheduler Daily Schedule

From `platform-scheduler.py`:

| Time | Task | Description |
|------|------|-------------|
| 07:00 | City tagger | Tag obits by city/region |
| 07:30 | Chicago Frazer | Frazer CMS obits for Chicago |
| 07:45 | Nashville Frazer | Frazer CMS obits for Nashville |
| 08:00 | Legacy nationwide + Atlanta Frazer | Parallel: nationwide + Atlanta |
| 08:30 | Extractor | scrape_raw → regex extraction → clean leads |
| 09:00 | Obituary miner | Pioneer Press local MN obituaries |
| 09:30 | Chicago guestbook | Legacy.com guestbook tributes (300 limit) |
| 10:00 | Nashville guestbook | Legacy.com guestbook tributes (300 limit) |
| 10:30 | Atlanta guestbook | Legacy.com guestbook tributes (300 limit) |
| 11:00 | Email quality | Quality check extracted emails |
| 12:00 | Health check | Daily pipeline health verification |
| 14:00 | Chicago guestbook (afternoon) | Second pass, 300 limit |
| 14:30 | Nashville guestbook (afternoon) | Second pass, 300 limit |
| 15:00 | Atlanta guestbook (afternoon) | Second pass, 300 limit |

Each task runs as a subprocess. The scheduler checks every 30s and runs tasks within a 2-minute window of their scheduled time. Tracks last-run state to avoid duplicate runs.

## Key Scraping Techniques

### Frazer CMS (from `frazer-scraper.py`)
- Detect: GET `/sitemap.xml` → check for `obituaries-sitemap` in XML
- Scrape: parse sitemap XML → extract `<loc>` URLs from obituary sitemaps
- Extract name from URL path: `/obituaries/john-smith` → "John Smith"
- Polite delay: 0.3s between URL fetches
- City-targeted: each city has its own list of known Frazer funeral homes in `frazer_targets.json`

### Guestbook API (from `guestbook-scraper.py`)
- URL: `https://www.legacy.com/api/_frontend/v3/guestbooks/{GBID}`
- Parse JSON response → extract `tributes[].name` and `tributes[].relationship`
- Filter out "Anonymous" and empty names
- Rate limit: 1.5s between API calls

### Two-Step Scrape→Extract (from `extractor.py`)
1. **Scraper** fetches URLs → stores raw HTML in `lead_scraper.scrape_raw`
2. **Extractor** reads `scrape_raw` → runs regex/pattern matching:
   - URL path analysis: `/about/john-smith` → "John Smith" (80% conf)
   - Title split: "John Smith | Company" (75% conf)
   - Description keywords: "Meet John Smith" (70% conf)
   - Email local part: `john.doe@` → "John Doe" (50% conf)
   - Body context analysis (75% conf)
3. Writes clean person records to `oliabo_leads`

This separation means scraping runs fast without waiting for LLM, and extraction can be re-run when logic improves.

### Lead Cross-Enricher (from `lead-cross-enricher.py`)
- Takes leads from news_trigger and forum_intent sources
- Searches SearXNG for Name + Company + "LinkedIn" and Name + "Email"
- Extracts LinkedIn URLs and email addresses from search results
- Scores leads: 0-10 based on enrichment quality
- Writes enriched data back to `oliabo_leads` with `source='cross_enriched'`

### Email Shared Resolver (from `email-shared-resolver.py`)
- Finds emails linked to multiple leads (shared/household accounts)
- Runs holehe on shared emails to determine actual owner
- Checks Instagram API (local-part as username) for profile name matches
- Only unlinks when social data proves ownership

## Relationship to Alpha Pipeline

| Aspect | Alpha (people-discovery) | Foxtrot4 (scraping-platform) |
|--------|-------------------------|------------------------------|
| Primary function | Enrichment (MSV → holehe) | Discovery (obituaries → names) |
| Tools | Playwright, SearXNG, holehe | urllib, regex, SearXNG |
| Runtime | 24/7 daemon (systemd services) | Scheduled daily jobs (scheduler) |
| DB connection | localhost:5432 | 100.118.53.47:5432 (Tailscale) |
| Table target | oliabo_leads ← people ← emails | scrape_raw → oliabo_leads |

The two machines form a complementary pipeline:
- Foxtrot4 discovers names (Frazer, guestbooks, obituaries, news) → `oliabo_leads`
- Alpha enriches names (MSV → SearXNG → holehe) → `emails` + `people`
