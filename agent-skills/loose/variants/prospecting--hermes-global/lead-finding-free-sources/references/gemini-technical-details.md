# Gemini Technical Details — June 10, 2026

## Old Reddit RSS (for forum intention monitoring)

**Key discovery:** Old Reddit RSS feeds work without an API key. Append `.rss` to any subreddit URL.

```
https://old.reddit.com/r/antiMLM/new.rss
https://old.reddit.com/r/entrepreneur/new.rss
https://old.reddit.com/r/sidehustle/new.rss
https://old.reddit.com/r/minnesota/new.rss
```

**Rate limit:** Once every 10-15 minutes per subreddit. Rotate User-Agent string between requests.
**Pushshift:** Effectively dead for general scraping. Do not use.
**Official Reddit API:** Free tier is non-commercial only — will get access revoked if used for lead gen.

## RSS-to-JSON (no external service needed)

Use Python `feedparser` library instead of rss2json.com or any third-party gateway:

```bash
pip3 install --break-system-packages feedparser
```

```python
import feedparser
feed = feedparser.parse('https://www.mpr.org/rss/business/index.xml', agent=UA)
for entry in feed.entries:
    title = entry.get('title', '')
    link = entry.get('link', '')
    published = entry.get('published', '')
```

Key fields: `title`, `link`, `description`, `published`, `author`, `content`, `summary`.
n8n also has a built-in "RSS Read" node if orchestrating via n8n.

## UK Companies House API

- **Cost:** Free for commercial use
- **API key required:** Yes — register on Companies House Developer Hub for a Live API key
- **Rate limit:** 600 requests per 5 minutes per application (429 if exceeded)

## Denmark CVR API (business registry)

- **cvrapi.dk:** Third-party wrapper. Small free tier; paid for commercial/bulk.
- **Official alternative (virk.dk):** Danish Business Authority's Elasticsearch API. Free. Requires account creation at the DBA to get credentials.

## Australia Business Registry

- **ASIC (asic.gov.au):** Charges for bulk data access (AUD fees apply). Not free.

## Canada Business Registries

- **Ontario/BC:** Most provincial registers now offer free basic search and, in some cases, open data access.
- Check each province individually — no unified API.

## New Zealand Companies Register

- **companies-register.companiesoffice.govt.nz:** Free API with shareholder and officer data. One of the few non-EU registries with accessible API.

## Estonia e-Business Register

- **rik.ee:** Known for high digital transparency. Moving toward tiered model but still a top source for verified entity data.

## Legacy.com React/Next.js Person Data Extraction

Individual Legacy.com obituary URLs redirect to search pages. Person data is in React Server Components hydration chunks — NOT in `__NEXT_DATA__`.

**Extraction pattern (double-escaped JSON):**

```python
import re

# The raw HTML has: \\"full_name\\":\\"Name\\"
# Python regex sees: \"full_name\":\"Name\"
# Regex: \\\\\\"full_name\\\\\\":\\\\\\"([^\\\\]+)\\\\\"

names = re.findall(r'\\"full_name\\":\\"([^\\]+)\\"', html)

bios = re.findall(r'\\"bio\\":\\"((?:[^\\]|\\.)*?)\\"', html)

cities = re.findall(r'\\"locality\\":\\"([^\\]+)\\"', html)
```

Each search results page can contain 50+ person entries, each with `full_name`, `bio`, `locality`, `person_id`, `birth_date`, `death_date`, and funeral home info.

## SearXNG vs RSS vs Direct API

| Method | Best For | Speed | Reliability |
|--------|----------|-------|-------------|
| SearXNG | One-off searches, broad discovery | Slow (5-20s) | ~25% success rate |
| RSS feeds | Daily monitoring, MN business news | Fast (<1s) | High |
| Direct APIs (holehe, Instagram) | Individual enrichment | Medium (2-10s) | High |
| Sitemap XML | Bulk data collection | Fast | Very high |
