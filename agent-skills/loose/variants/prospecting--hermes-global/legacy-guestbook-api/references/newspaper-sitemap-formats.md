# Legacy.com Sitemap Formats

There are TWO distinct sitemap formats on Legacy.com. Understanding the difference saves hours of debugging.

## Format 1: Paid-Obits Sitemaps (News Format)

**URL pattern:** `https://www.legacy.com/paid-obits-from-last-2-days-sitemap-{1..10}.xml`

**XML structure:** Uses `<news:news>` namespace with `<news:title>` and `<news:publication_date>`.

```xml
<url xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
  <loc>https://www.legacy.com/us/obituaries/name/john-smith-obituary?id=12345</loc>
  <news:news>
    <news:publication><news:name>Legacy.com</news:name></news:publication>
    <news:publication_date>2026-06-11T00:00:00Z</news:publication_date>
    <news:title>John Smith Obituary - Edina | Legacy.com</news:title>
  </news:news>
</url>
```

**Parsing:** Extract name from `<news:title>` (before " Obituary"), date from `<news:publication_date>`.

**Script:** `legacy-nationwide.py` — already handles this format.

## Format 2: Newspaper Sitemaps (Standard Format)

**URL pattern:** `https://www.legacy.com/obituaries/{newspaper}/obituary-sitemap.xml`

**XML structure:** Standard `urlset` with `<loc>` and `<lastmod>` only. NO `<news:title>`, NO `<news:publication_date>`.

```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://www.legacy.com/us/obituaries/tennessean/name/jane-doe-obituary?id=19876543</loc>
    <lastmod>2026-06-09T12:14:00+00:00</lastmod>
  </url>
</urlset>
```

**Parsing:** Extract name from the URL path pattern `/name/{lastname}/{firstname}-obituary`.
- Split on `/name/` → get `{lastname}/{firstname}-obituary`
- Reverse: `{firstname} {lastname}`
- Title-case the result

```python
def parse_name_from_url(url):
    m = re.search(r'/name/([^/]+(?:/[^/]+)?)(?:-obituary)?', url)
    if m:
        slug = m.group(1)
        parts = slug.split('/')
        if len(parts) >= 2:
            # Reverse: URL has lastname/firstname, we want firstname lastname
            first = parts[-1].replace('-', ' ').title()
            last = parts[0].replace('-', ' ').title()
            return f"{first} {last}"
        return slug.replace('-', ' ').title()
    return ""
```

**Date:** Use `<lastmod>` for the approximate date.

**Count:** Each newspaper sitemap has ~6,000-10,000 entries.

## Key Discovery (June 11, 2026)

The newspaper-specific sitemaps (832 total, 445 recently updated) contain the SAME obituary URLs as the paid-obits sitemaps. The URLs are identical — same `legacy.com/us/obituaries/{newspaper}/name/...` paths. This means:

- **Newspaper sitemaps do NOT yield new data** if you're already running `legacy-nationwide.py`
- **However:** Some newspaper sitemaps have obituaries dating back to **2007** whereas paid-obits sitemaps only cover the last ~2 years. So for **historical backfill**, newspaper sitemaps are valuable
- **The Tennessean sitemap** confirmed: 10,000 obituaries dating back to 2007

## When to Use Each

| Sitemap Type | Coverage | Use Case |
|-------------|----------|----------|
| Paid-obits (last 2 days) | Rolling 2-day window | Daily fresh obits (current pipeline) |
| Newspaper-specific | 2007-present | Historical backfill for specific cities |
| By-name index | ~1 year back | Name-based browsing, not individual obits |

## How to Access Newspaper Sitemaps

All 832 newspaper sitemaps are listed in the root index:
```
https://www.legacy.com/obituaries/obituary-sitemap-root.xml
```

Each entry contains:
```xml
<sitemap>
  <loc>https://www.legacy.com/obituaries/tennessean/obituary-sitemap.xml</loc>
  <lastmod>2026-03-11T14:31:00+00:00</lastmod>
</sitemap>
```

To filter by state, extract the newspaper slug (e.g., `tennessean`) and map it. Not all slugs map cleanly to states — only ~178 of 832 have identifiable state codes.
