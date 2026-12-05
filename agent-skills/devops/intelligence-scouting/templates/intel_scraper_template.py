# Intel Scraper Template

## Purpose
Reusable hourly scraper for intelligence discovery. Configured via RSS_FEEDS, GITHUB_ATOMS, FORUM_RSS dicts.

## Usage
```bash
python3 intel_scraper.py
```

## Configuration
Edit the dicts at top of file:
- `RSS_FEEDS` — Dict of name -> RSS URL
- `GITHUB_ATOMS` — Dict of name -> GitHub commits Atom URL
- `FORUM_RSS` — Dict of name -> Forum RSS URL
- `ENTITY_KEYWORDS` — Dict of entity -> list of keywords
- `HIGH_VALUE_TERMS` — List of terms that boost priority score

## Dependencies
- feedparser (pip install feedparser)
- requests (pip install requests)
- psycopg2 (pip install psycopg2-binary)
- lib.db_connect from /home/dealsdesk/scripts/lib/db_connect.py

## Database Tables Required
- intel_sources
- intel_items

## Cron
```cron
0 * * * * python3 /home/dealsdesk/scripts/intel_scraper.py
```

## Key Functions
- `fetch_rss_feed(url, source_name)` — Parse RSS, extract entities, return items
- `scrape_github_atom(atom_url, source_name)` — Parse GitHub commits Atom feed
- `scrape_forum_rss(url, source_name)` — Parse forum RSS
- `extract_entities(text, content)` — Match ENTITY_KEYWORDS
- `classify_priority(title, content)` — Score 0-100 based on HIGH_VALUE_TERMS
- `calculate_priority(title, content, tags)` — Combined source + content score
- `insert_intel_item(...)` — Upsert with url_hash dedup

## Adding New Sources
1. Add to appropriate dict (RSS_FEEDS, GITHUB_ATOMS, FORUM_RSS)
2. INSERT into intel_sources table with matching name
3. Source will be picked up on next hourly run

## Entity Keywords Format
```python
ENTITY_KEYWORDS = {
    'EntityName': ['keyword1', 'keyword2', 'alias'],
}
```

## High-Value Terms Format
```python
HIGH_VALUE_TERMS = [
    'term1', 'term2', 'phrase three',
]
```

## Output
Logs to stdout. Inserts/updates intel_items table. Updates intel_sources.last_fetched_at.