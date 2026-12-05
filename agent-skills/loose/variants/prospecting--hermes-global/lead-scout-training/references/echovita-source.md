# Echovita Obituary Source — Discovery & Scraping

## Discovery (June 11, 2026)

Echovita.com has publicly accessible obituary sitemaps. The robots.txt explicitly allows scraping of obituary pages.

**Sitemap URL:** `https://www.echovita.com/us/sitemap-obit-2500`

**Volume:** ~2,500 US obituary URLs per sitemap. Additional sitemaps (-2, -3, etc.) appear to return 200 but contain only 2 index/navigation URLs each. The `sitemap-obithuman-50` variant has only 50 entries.

**URL format:** `https://www.echovita.com/us/obituaries/{state}/{city}/{name-slug}-{id}`

This state+city encoding makes Echovita ideal for city-specific scraping — each URL already includes the state and city in the path.

## How It Works

1. Fetch the sitemap at `echovita.com/us/sitemap-obit-2500`
2. Parse all `<loc>` URLs
3. Filter to obituary URLs (contain `/obituaries/` and have 7+ path segments)
4. Extract state (path segment 5), city (segment 6), name (segment 7)
5. Insert into obituary_raw + oliabo_leads with source='echovita'

## State/City Extraction

```python
def parse_obituary_url(url):
    parts = url.split('/')
    state_code = parts[5]     # e.g. 'mn', 'tn', 'il'
    city_slug = parts[6]      # e.g. 'blue-earth'
    city = city_slug.replace('-', ' ').title()
    name_slug = parts[7]
    m = re.match(r'^(.+?)-\d+$', name_slug)
    if m:
        name = m.group(1).replace('-', ' ').title()
    return state_code, city, name
```

## State Distribution (from sitemap sample)

Top states: TX (221), OH (141), NY (130), PA (118), NC (115), GA (109), FL (106), IL (99), CA (98), MI (88). Covers all 50 states.

## Status

Loaded successfully on June 11, 2026. Added ~728 leads to the pipeline in initial batch. Added to Foxtrot4 scheduler for daily runs alongside Frazer CMS and guestbook scrapers.

## Comparison to Legacy.com

| Feature | Echovita | Legacy.com |
|---------|----------|------------|
| Sitemap access | Public, single sitemap | Public, multiple formats |
| Volume per run | ~2,500 obits | ~5,000 obits/day |
| State encoding | In URL path | In <news:title> or URL |
| Historical depth | Recent only | 2007-present (newspaper sitemaps) |
| Guestbook API | No | Yes (open, unauthenticated) |
| Robots.txt | Allows obituary pages | Allows |

Echovita is a supplementary source — smaller volume than Legacy but with cleaner city/state encoding, making it easier to tag by city.
